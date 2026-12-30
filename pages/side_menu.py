from playwright.async_api import Page, expect


class SideMenu:
    def __init__(self, page: Page):
        self.open_button = page.get_by_role("button", name="Open Menu")
        self.logout_link = page.get_by_test_id("logout-sidebar-link")

    async def open(self) -> None:
        await self.open_button.click()

    async def expect_open(self) -> None:
        await expect(self.logout_link).to_be_visible()

    async def logout(self) -> None:
        await self.logout_link.click()
