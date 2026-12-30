"""Reads the downloaded receipt to check it. Never writes to the file."""
from pathlib import Path

from pypdf import PdfReader

from core.errors import ReceiptMismatchError
from core.models import Order


def check_receipt(path: Path, order: Order, buyer: str, postal_code: str) -> None:
    if not path.read_bytes().startswith(b"%PDF-"):
        raise ReceiptMismatchError(f"{path.name} is not a PDF")

    text = "\n".join(page.extract_text() for page in PdfReader(path).pages)
    compact = "".join(text.split())  # ignore how the PDF breaks lines and columns

    expected = [buyer, postal_code]
    expected += [f"{name}${price}" for name, price in order.items.items()]
    expected += [f"Item total${order.item_total}", f"Tax${order.tax}", f"Total${order.total}"]

    missing = [value for value in expected if "".join(value.split()) not in compact]
    if missing:
        raise ReceiptMismatchError(f"Receipt does not match the order. Missing: {missing}")
