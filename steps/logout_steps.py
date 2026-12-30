from core.bdd import step
from core.context import Context


@step("I return to the application")
async def return_to_application(ctx: Context):
    await ctx.page.bring_to_front()
    if "checkout-complete" not in ctx.page.url:  # only when a retry starts further along
        await ctx.page.goto(f"{ctx.settings.base_url.rstrip('/')}/checkout-complete.html")


@step("I click Back Home")
async def click_back_home(ctx: Context):
    await ctx.confirmation.back_home()


@step("I open the menu")
async def open_menu(ctx: Context):
    await ctx.menu.open()


@step("the menu is displayed")
async def menu_is_displayed(ctx: Context):
    await ctx.menu.expect_open()


@step("I click Logout")
async def click_logout(ctx: Context):
    await ctx.menu.logout()


@step("I close the browser")
async def close_browser(ctx: Context):
    await ctx.session.close()


@step("the browser session is ended")
async def browser_session_is_ended(ctx: Context):
    assert ctx.session.is_closed, "The browser is still open"
