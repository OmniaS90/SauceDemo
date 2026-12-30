from pages.base_page import BasePage


class ProductsPage(BasePage):
    TITLE = "Products"

    async def open_product(self, name: str) -> None:
        await self.page.get_by_test_id("inventory-item-name").and_(
            self.page.get_by_text(name, exact=True)
        ).click()
