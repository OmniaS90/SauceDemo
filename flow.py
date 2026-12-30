"""TC-001 as a Prefect flow. The test steps are in features/tc001_order_processing.feature.

Run it now:           python flow.py
Without the email:    python flow.py --dry-run
From the dashboard:   python serve.py
"""
import argparse
import asyncio
import logging

from prefect import flow, task
from prefect.cache_policies import NO_CACHE

import steps  # noqa: F401  (registers the step functions)
from core.bdd import load_feature, run_scenario
from core.browser import BrowserSession
from core.config import PROJECT_ROOT, Settings
from core.context import Context
from core.errors import NonRetryableError
from core.run_log import log, start_log_file

FEATURE = PROJECT_ROOT / "features" / "tc001_order_processing.feature"


async def is_recoverable(task_, task_run, state) -> bool:
    """Skip the retry when another attempt cannot help."""
    error = await state.result(raise_on_failure=False)
    return not isinstance(error, NonRetryableError)


def log_task_failure(task_, task_run, state) -> None:
    logging.getLogger("tc001").error(f"Task '{task_.name}' FAILED | {state.message}")


# The browser cannot be cached or stored, so caching is off for every task.
COMMON = dict(cache_policy=NO_CACHE, persist_result=False, on_failure=[log_task_failure])
RETRY = dict(retries=2, retry_delay_seconds=5, retry_condition_fn=is_recoverable)


async def run_as_task(name: str, scenario: list, ctx: Context) -> None:
    log(f"Task {name}: started")
    await run_scenario(scenario, ctx)
    log(f"Task {name}: completed")


@task(name="Login", **COMMON, **RETRY)
async def login(scenario: list, ctx: Context) -> None:
    await run_as_task("Login", scenario, ctx)


# No retries here: trying again could place a second order.
@task(name="Place Order", retries=0, **COMMON)
async def place_order(scenario: list, ctx: Context) -> None:
    await run_as_task("Place Order", scenario, ctx)


@task(name="Download PDF", **COMMON, **RETRY)
async def download_pdf(scenario: list, ctx: Context) -> None:
    await run_as_task("Download PDF", scenario, ctx)


@task(name="Send Email", **COMMON, **RETRY)
async def send_email(scenario: list, ctx: Context) -> None:
    await run_as_task("Send Email", scenario, ctx)


@task(name="Logout", **COMMON, **RETRY)
async def logout(scenario: list, ctx: Context) -> None:
    await run_as_task("Logout", scenario, ctx)


@flow(name="TC-001 Order Processing")
async def order_processing(dry_run: bool = False) -> None:
    """Runs the tasks in order. A failed task stops everything after it."""
    settings = Settings()
    log(f"Run started. Log file: {start_log_file(settings.log_dir)}")

    session = BrowserSession(settings)
    try:
        # Check the feature file and email settings before anything is ordered.
        scenarios = load_feature(FEATURE)
        if not dry_run:
            settings.check_email_settings()
        ctx = Context(settings, session, dry_run)

        # return_state + wait_for: Prefect itself blocks a task whose prerequisite failed,
        # and the dashboard shows it as NotReady.
        logged_in = await login(scenarios["login"], ctx, return_state=True)
        ordered = await place_order(
            scenarios["place_order"], ctx, wait_for=[logged_in], return_state=True
        )
        downloaded = await download_pdf(
            scenarios["download_pdf"], ctx, wait_for=[ordered], return_state=True
        )
        emailed = await send_email(
            scenarios["send_email"], ctx, wait_for=[downloaded], return_state=True
        )
        logged_out = await logout(
            scenarios["logout"], ctx, wait_for=[emailed], return_state=True
        )

        for state in (logged_in, ordered, downloaded, emailed, logged_out):
            await state.result()  # raises the first real failure, so the flow fails too
        log("Run completed" + (" (dry run, no email sent)" if dry_run else ": all 26 steps passed"))
    except Exception as error:
        log(f"Run failed: {type(error).__name__}: {error}", logging.ERROR)
        raise
    finally:
        try:
            await asyncio.wait_for(session.close(), timeout=15)
        except Exception as error:  # a cleanup problem must not hide the real failure
            log(f"Browser cleanup problem: {type(error).__name__}: {error}", logging.WARNING)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run TC-001 once")
    parser.add_argument("--dry-run", action="store_true", help="do everything except send the email")
    asyncio.run(order_processing(dry_run=parser.parse_args().dry_run))
