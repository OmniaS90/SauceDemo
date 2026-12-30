from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Order:
    """What the site showed on the overview page. The receipt is checked against it."""

    items: dict[str, Decimal]
    item_total: Decimal
    tax: Decimal
    total: Decimal


def money(text: str) -> Decimal:
    """'Item total: $39.98' -> Decimal('39.98')"""
    return Decimal(text.rsplit("$", 1)[1].strip())
