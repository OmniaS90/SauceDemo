from decimal import Decimal

from playwright.async_api import Page, expect

from core.models import money
from pages.base_page import BasePage


class ProductDetailsPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.name = page.get_by_test_id("inventory-item-name")
        self.price = page.get_by_test_id("inventory-item-price")
        self.add_button = page.get_by_test_id("add-to-cart")
        self.remove_button = page.get_by_test_id("remove")
        self.back_button = page.get_by_test_id("back-to-products")

    async def expect_product(self, name: str) -> None:
        # Wait for this page first: the product list uses the same test id for names.
        await expect(self.back_button).to_be_visible()
        await expect(self.name).to_have_text(name)

    async def read_price(self) -> Decimal:
        return money(await self.price.inner_text())

    async def add_to_cart(self) -> None:
        await self.add_button.click()

    async def expect_added(self) -> None:
        await expect(self.remove_button).to_be_visible()

    async def back_to_products(self) -> None:
        await self.back_button.click()
