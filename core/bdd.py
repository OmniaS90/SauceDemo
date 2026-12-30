"""Runs the plain-English scenarios: matches each line to its @step function and calls it."""
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
import logging
from pathlib import Path
import re

from gherkin.parser import Parser
from parse import compile as compile_pattern

from core.context import Context
from core.run_log import log

STEP_COMMENT = re.compile(r"#\s*Step\s+(\d+)", re.IGNORECASE)

_registry: list[tuple] = []  # (compiled pattern, function)


class StepDefinitionError(Exception):
    """A line in the feature file has no matching step function, or more than one."""


class StepSkipped(Exception):
    """Raise inside a step to mark it as skipped instead of passed."""


def step(pattern: str):
    """Link a sentence to a function. {name} catches a value, {name:d} a whole number."""

    def register(function: Callable) -> Callable:
        _registry.append((compile_pattern(pattern, case_sensitive=True), function))
        return function

    return register


@dataclass(frozen=True)
class Line:
    number: int | None  # step number in the TC-001 document
    text: str  # with its keyword, as written in the feature file
    function: Callable
    values: dict


def load_feature(path: Path) -> dict[str, list[Line]]:
    """Return {tag: lines}. Every line is matched here, so a typo stops the run at the start."""
    document = Parser().parse(path.read_text(encoding="utf-8"))
    numbers = {
        comment["location"]["line"]: int(found.group(1))
        for comment in document["comments"]
        if (found := STEP_COMMENT.search(comment["text"]))
    }

    scenarios = {}
    for child in document["feature"]["children"]:
        scenario = child["scenario"]
        lines = []
        for item in scenario["steps"]:
            line_number = item["location"]["line"]
            above = [n for n in numbers if scenario["location"]["line"] < n < line_number]
            function, values = _match(item["text"], f"{path.name}, line {line_number}")
            lines.append(
                Line(
                    number=numbers[max(above)] if above else None,
                    text=item["keyword"] + item["text"],
                    function=function,
                    values=values,
                )
            )
        for tag in scenario["tags"]:
            scenarios[tag["name"].lstrip("@")] = lines
    return scenarios


def _match(text: str, where: str) -> tuple[Callable, dict]:
    matches = [
        (function, result.named)
        for pattern, function in _registry
        if (result := pattern.parse(text)) is not None
    ]
    if not matches:
        raise StepDefinitionError(f'No step function matches "{text}" ({where})')
    if len(matches) > 1:
        names = ", ".join(function.__name__ for function, _ in matches)
        raise StepDefinitionError(f'"{text}" matches more than one function: {names} ({where})')
    return matches[0]


async def run_scenario(lines: list[Line], ctx: Context) -> None:
    for line in lines:
        label = f"Step {line.number:02d}" if line.number else "Step --"
        try:
            await line.function(ctx, **line.values)
        except StepSkipped as reason:
            log(f"{label} SKIP | {line.text} | {reason}", logging.WARNING)
        except Exception as error:
            log(f"{label} FAIL | {line.text} | {type(error).__name__}: {error}", logging.ERROR)
            await _screenshot(ctx, line.number or 0)
            raise
        else:
            log(f"{label} PASS | {line.text}")


async def _screenshot(ctx: Context, number: int) -> None:
    page = ctx.session.page
    if page is None or page.is_closed():
        return
    path = ctx.settings.screenshot_dir / f"step{number:02d}_{datetime.now():%Y-%m-%d_%H-%M-%S}.png"
    try:
        await page.screenshot(path=path, full_page=True)
        log(f"Screenshot saved: {path}", logging.ERROR)
    except Exception as error:  # never hide the real failure
        log(f"Could not take a screenshot: {error}", logging.WARNING)
