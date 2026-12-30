class NonRetryableError(Exception):
    """Trying again cannot help, or could repeat a side effect."""


class LoginRejectedError(NonRetryableError):
    pass


class ReceiptMismatchError(NonRetryableError):
    pass


class EmailRejectedError(NonRetryableError):
    pass


class EmailOutcomeUnknownError(NonRetryableError):
    """The connection dropped mid-send, so a retry could deliver the email twice."""


class TemporaryEmailError(Exception):
    """The email was definitely not accepted, so it is safe to retry."""
