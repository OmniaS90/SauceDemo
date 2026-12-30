from decimal import Decimal

from playwright.async_api import Page, expect

from core.models import Order, money
from pages.base_page import BasePage


class CheckoutOverviewPage(BasePage):
    TITLE = "Checkout: Overview"

    def __init__(self, page: Page):
        super().__init__(page)
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.item_total = page.get_by_test_id("subtotal-label")
        self.tax = page.get_by_test_id("tax-label")
        self.total = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")

    async def read_order(self) -> Order:
        names = await self.item_names.all_inner_texts()
        prices = [money(text) for text in await self.item_prices.all_inner_texts()]
        return Order(
            items=dict(zip(names, prices, strict=True)),
            item_total=money(await self.item_total.inner_text()),
            tax=money(await self.tax.inner_text()),
            total=money(await self.total.inner_text()),
        )

    async def expect_order(self, expected_items: dict[str, Decimal]) -> Order:
        """Prices must match the product pages, and the sums must add up."""
        await expect(self.item_names).to_have_text(list(expected_items))
        order = await self.read_order()
        assert order.items == expected_items, f"Items: expected {expected_items}, got {order.items}"
        assert order.item_total == sum(expected_items.values()), f"Wrong item total: {order.item_total}"
        assert order.total == order.item_total + order.tax, f"Wrong total: {order.total}"
        return order

    async def finish(self) -> None:
        await self.finish_button.click()
