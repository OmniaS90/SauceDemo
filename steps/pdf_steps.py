import hashlib
from pathlib import Path

from core.bdd import step
from core.context import Context
from core.run_log import log
from services.receipt_service import check_receipt


@step("I click Generate PDF order")
async def click_generate_pdf(ctx: Context):
    ctx.download = await ctx.confirmation.generate_pdf()


@step("the PDF is downloaded")
async def pdf_is_downloaded(ctx: Context):
    failure = await ctx.download.failure()
    if failure:
        raise RuntimeError(f"Download failed: {failure}")


@step("I save the PDF to the downloads folder")
async def save_pdf(ctx: Context):
    ctx.pdf = ctx.settings.download_dir / Path(ctx.download.suggested_filename).name
    await ctx.download.save_as(ctx.pdf)
    log(f"PDF saved: {ctx.pdf} (SHA-256 {hashlib.sha256(ctx.pdf.read_bytes()).hexdigest()})")


@step("the PDF matches my order")
async def pdf_matches_order(ctx: Context):
    buyer = f"{ctx.settings.first_name} {ctx.settings.last_name}"
    check_receipt(ctx.pdf, ctx.order, buyer, ctx.settings.postal_code)
