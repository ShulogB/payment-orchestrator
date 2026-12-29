class UnknownPayment(Exception):
    """The event refers to a payment we do not have (yet)."""


class AmountMismatch(Exception):
    """The amount in the event is not the amount we expected."""


def handle_event(event: dict) -> None:
    """Apply a payment provider event exactly once.

    Example event:
        {"id": "evt_1", "reference": "order-1", "status": "approved", "amount": "100.00"}
    """
    raise NotImplementedError
