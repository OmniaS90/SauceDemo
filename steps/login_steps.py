from core.bdd import step
from core.context import Context


@step("I open the SauceDemo website")
async def open_website(ctx: Context):
    await ctx.open_browser()
    await ctx.login.open(ctx.settings.base_url)


@step("I enter a valid username and password")
async def enter_credentials(ctx: Context):
    await ctx.login.enter_credentials(
        ctx.settings.sauce_username, ctx.settings.sauce_password.get_secret_value()
    )


@step("the credentials are entered")
async def credentials_are_entered(ctx: Context):
    await ctx.login.expect_credentials_entered(ctx.settings.sauce_username)


@step("I click Login")
async def click_login(ctx: Context):
    await ctx.login.submit()
