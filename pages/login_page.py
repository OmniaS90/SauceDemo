from playwright.async_api import Page, expect

from core.errors import LoginRejectedError


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = page.get_by_test_id("username")
        self.password = page.get_by_test_id("password")
        self.login_button = page.get_by_test_id("login-button")
        self.error = page.get_by_test_id("error")

    async def open(self, url: str) -> None:
        await self.page.goto(url)

    async def expect_loaded(self) -> None:
        await expect(self.login_button).to_be_visible()

    async def enter_credentials(self, username: str, password: str) -> None:
        await self.username.fill(username)
        await self.password.fill(password)

    async def expect_credentials_entered(self, username: str) -> None:
        # Check only that the password is filled, so a failed check does not print it.
        await expect(self.username).to_have_value(username)
        await expect(self.password).not_to_have_value("")

    async def submit(self) -> None:
        await self.login_button.click()
        products_title = self.page.get_by_test_id("title")
        await expect(products_title.or_(self.error)).to_be_visible()
        if await self.error.is_visible():
            raise LoginRejectedError(await self.error.inner_text())
