from core.bdd import step
from core.context import Context


@step("the {name} page is displayed")
async def page_is_displayed(ctx: Context, name):
    pages = {
        "Login": ctx.login,
        "Products": ctx.products,
        "Cart": ctx.cart,
        "Checkout Information": ctx.checkout_info,
        "Order Overview": ctx.overview,
        "Order Confirmation": ctx.confirmation,
    }
    await pages[name].expect_loaded()
