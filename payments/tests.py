from decimal import Decimal

from django.test import TestCase

from .models import LedgerEntry, Payment
from .services import AmountMismatch, UnknownPayment, handle_event


def event(event_id="evt_1", status="approved", amount="100.00"):
    return {"id": event_id, "reference": "order-1", "status": status, "amount": amount}


class HandleEventTests(TestCase):
    def create_payment(self):
        return Payment.objects.create(reference="order-1", amount=Decimal("100.00"))

    def test_approves_and_credits_once(self):
        payment = self.create_payment()
        handle_event(event())
        payment.refresh_from_db()
        self.assertEqual(payment.status, "approved")
        self.assertEqual(LedgerEntry.objects.count(), 1)

    def test_same_event_twice_credits_once(self):
        self.create_payment()
        handle_event(event())
        handle_event(event())
        self.assertEqual(LedgerEntry.objects.count(), 1)

    def test_two_different_approved_events_credit_once(self):
        self.create_payment()
        handle_event(event("evt_1"))
        handle_event(event("evt_2"))
        self.assertEqual(LedgerEntry.objects.count(), 1)

    def test_failed_event_can_be_retried(self):
        with self.assertRaises(UnknownPayment):
            handle_event(event())
        payment = self.create_payment()
        handle_event(event())
        payment.refresh_from_db()
        self.assertEqual(payment.status, "approved")

    def test_wrong_amount_is_not_approved(self):
        payment = self.create_payment()
        with self.assertRaises(AmountMismatch):
            handle_event(event(amount="1.00"))
        payment.refresh_from_db()
        self.assertEqual(payment.status, "pending")

    def test_late_rejection_does_not_undo_approval(self):
        payment = self.create_payment()
        handle_event(event("evt_1"))
        handle_event(event("evt_2", status="rejected"))
        payment.refresh_from_db()
        self.assertEqual(payment.status, "approved")
