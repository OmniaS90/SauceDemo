from decimal import Decimal
from email.message import EmailMessage
from pathlib import Path

from playwright.async_api import Download

from core.browser import BrowserSession
from core.config import Settings
from core.models import Order
from pages.cart_page import CartPage
from pages.checkout_info_page import CheckoutInfoPage
from pages.checkout_overview_page import CheckoutOverviewPage
from pages.login_page import LoginPage
from pages.order_complete_page import OrderCompletePage
from pages.product_details_page import ProductDetailsPage
from pages.products_page import ProductsPage
from pages.side_menu import SideMenu


class Context:
    """Passed to every step as ctx: the page objects, plus what earlier steps found out."""

    def __init__(self, settings: Settings, session: BrowserSession, dry_run: bool):
        self.settings = settings
        self.session = session
        self.dry_run = dry_run

        self.prices: dict[str, Decimal] = {}  # product name -> price on its details page
        self.order: Order | None = None
        self.download: Download | None = None
        self.pdf: Path | None = None
        self.email: EmailMessage | None = None

    async def open_browser(self) -> None:
        self.page = page = await self.session.new_page()
        self.login = LoginPage(page)
        self.products = ProductsPage(page)
        self.details = ProductDetailsPage(page)
        self.cart = CartPage(page)
        self.checkout_info = CheckoutInfoPage(page)
        self.overview = CheckoutOverviewPage(page)
        self.confirmation = OrderCompletePage(page)
        self.menu = SideMenu(page)
