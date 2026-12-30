from playwright.async_api import Page, expect

from pages.base_page import BasePage


class CheckoutInfoPage(BasePage):
    TITLE = "Checkout: Your Information"

    def __init__(self, page: Page):
        super().__init__(page)
        self.first_name = page.get_by_test_id("firstName")
        self.last_name = page.get_by_test_id("lastName")
        self.postal_code = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")

    async def enter_first_name(self, value: str) -> None:
        await self.first_name.fill(value)
        await expect(self.first_name).to_have_value(value)

    async def enter_last_name(self, value: str) -> None:
        await self.last_name.fill(value)
        await expect(self.last_name).to_have_value(value)

    async def enter_postal_code(self, value: str) -> None:
        await self.postal_code.fill(value)
        await expect(self.postal_code).to_have_value(value)

    async def continue_to_overview(self) -> None:
        await self.continue_button.click()
