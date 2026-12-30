from playwright.async_api import Page, expect


class BasePage:
    """Parts shared by every page after login: title, cart icon, side menu."""

    TITLE: str = ""

    def __init__(self, page: Page):
        self.page = page
        self.title = page.get_by_test_id("title")
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")

    async def expect_loaded(self) -> None:
        await expect(self.title).to_have_text(self.TITLE)

    async def expect_cart_count(self, count: int) -> None:
        await expect(self.cart_badge).to_have_text(str(count))

    async def open_cart(self) -> None:
        await self.cart_link.click()
