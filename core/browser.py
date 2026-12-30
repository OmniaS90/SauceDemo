from playwright.async_api import Page, async_playwright, expect

from core.config import Settings


class BrowserSession:
    """One browser shared by all tasks in a run."""

    def __init__(self, settings: Settings):
        self._settings = settings
        self._playwright = None
        self._browser = None
        self._context = None
        self.page: Page | None = None

    async def new_page(self) -> Page:
        """Start clean. A retried login gets a fresh context: no cookies, empty cart."""
        if self._browser is None:
            self._playwright = await async_playwright().start()
            expect.set_options(timeout=self._settings.timeout_ms)
            self._playwright.selectors.set_test_id_attribute("data-test")
            self._browser = await self._playwright.chromium.launch(
                headless=self._settings.headless, slow_mo=self._settings.slow_mo_ms
            )
        if self._context:
            await self._context.close()
        self._context = await self._browser.new_context(accept_downloads=True)
        self._context.set_default_timeout(self._settings.timeout_ms)
        self.page = await self._context.new_page()
        return self.page

    @property
    def is_closed(self) -> bool:
        return self._browser is None

    async def close(self) -> None:
        """Safe to call more than once."""
        browser, playwright = self._browser, self._playwright
        self._browser = self._context = self._playwright = self.page = None
        try:
            if browser:
                await browser.close()
        finally:
            if playwright:
                await playwright.stop()
