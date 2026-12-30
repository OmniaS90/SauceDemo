from decimal import Decimal

from core.bdd import step
from core.context import Context
from core.run_log import log


@step('I select "{product}"')
async def select_product(ctx: Context, product):
    await ctx.products.open_product(product)


@step('the details of "{product}" are displayed')
async def product_details_are_displayed(ctx: Context, product):
    await ctx.details.expect_product(product)


@step('I extract the price of "{product}"')
async def extract_product_price(ctx: Context, product):
    ctx.prices[product] = await ctx.details.read_price()
    log(f"Price of {product}: ${ctx.prices[product]}")


@step("I add the product to the cart")
async def add_product_to_cart(ctx: Context):
    await ctx.details.add_to_cart()
    await ctx.details.expect_added()


@step("the cart contains {count:d} product")
@step("the cart contains {count:d} products")
async def cart_contains(ctx: Context, count):
    await ctx.details.expect_cart_count(count)


@step('assert the extracted price of "{product}" is ${price}')
async def extracted_price_is(ctx: Context, product, price):
    actual = ctx.prices.get(product)
    assert actual == Decimal(price), f"Price of {product}: expected ${price}, got ${actual}"


@step("I return to the products list")
async def return_to_products(ctx: Context):
    await ctx.details.back_to_products()


@step("I open the shopping cart")
async def open_cart(ctx: Context):
    await ctx.details.open_cart()


@step("the cart lists the products I selected")
async def cart_lists_products(ctx: Context):
    await ctx.cart.expect_items(list(ctx.prices))


@step("I click Checkout")
async def click_checkout(ctx: Context):
    await ctx.cart.checkout()


@step("I enter my first name")
async def enter_first_name(ctx: Context):
    await ctx.checkout_info.enter_first_name(ctx.settings.first_name)


@step("I enter my last name")
async def enter_last_name(ctx: Context):
    await ctx.checkout_info.enter_last_name(ctx.settings.last_name)


@step("I enter my postal code")
async def enter_postal_code(ctx: Context):
    await ctx.checkout_info.enter_postal_code(ctx.settings.postal_code)


@step("I click Continue")
async def click_continue(ctx: Context):
    await ctx.checkout_info.continue_to_overview()


@step("the order total is correct")
async def order_total_is_correct(ctx: Context):
    ctx.order = await ctx.overview.expect_order(ctx.prices)


@step("I click Finish")
async def click_finish(ctx: Context):
    await ctx.overview.finish()
