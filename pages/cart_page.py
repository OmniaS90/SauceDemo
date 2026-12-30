from playwright.async_api import Page, expect

from pages.base_page import BasePage


class CartPage(BasePage):
    TITLE = "Your Cart"

    def __init__(self, page: Page):
        super().__init__(page)
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.checkout_button = page.get_by_test_id("checkout")

    async def expect_items(self, names: list[str]) -> None:
        await expect(self.item_names).to_have_text(names)

    async def checkout(self) -> None:
        await self.checkout_button.click()
