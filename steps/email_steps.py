import asyncio

from core.bdd import StepSkipped, step
from core.context import Context
from services import email_service


@step("I compose an email to the recipient")
async def compose_email(ctx: Context):
    ctx.email = email_service.compose(ctx.settings, ctx.order)


@step("I attach the downloaded PDF")
async def attach_pdf(ctx: Context):
    email_service.attach_pdf(ctx.email, ctx.pdf)


@step("I send the email")
async def send_email(ctx: Context):
    if ctx.dry_run:
        raise StepSkipped("dry run, the email was NOT sent")
    await asyncio.to_thread(email_service.send, ctx.settings, ctx.email)


@step("the mail server accepts the email")
async def email_is_accepted(ctx: Context):
    # send() raises an error unless the server accepted the email, so getting here is the proof.
    if ctx.dry_run:
        raise StepSkipped("dry run")
