from playwright.async_api import Download, Page, expect

from pages.base_page import BasePage


class OrderCompletePage(BasePage):
    TITLE = "Checkout: Complete!"

    def __init__(self, page: Page):
        super().__init__(page)
        self.header = page.get_by_test_id("complete-header")
        self.generate_pdf_button = page.get_by_test_id("generate-pdf-order")
        self.back_home_button = page.get_by_test_id("back-to-products")

    async def expect_loaded(self) -> None:
        await super().expect_loaded()
        await expect(self.header).to_have_text("Thank you for your order!")

    async def generate_pdf(self) -> Download:
        async with self.page.expect_download() as download:
            await self.generate_pdf_button.click()
        return await download.value

    async def back_home(self) -> None:
        await self.back_home_button.click()
