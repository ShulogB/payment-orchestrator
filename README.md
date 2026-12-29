# Payment Orchestrator

A learning project: a small Django service that processes payment provider events safely.
All data is made up. No real provider credentials are used.

## Run the tests

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py test
```

## Exercise 1: idempotent webhook (in progress)

Implement `handle_event` in `payments/services.py`:

1. An approved event approves the payment and creates one ledger entry.
2. The same event delivered twice credits only once.
3. Two different events approving the same payment credit only once.
4. An event for an unknown payment fails, and can be retried once the payment exists.
5. An event with the wrong amount fails and leaves the payment pending.
6. A late rejection does not undo an approval.
