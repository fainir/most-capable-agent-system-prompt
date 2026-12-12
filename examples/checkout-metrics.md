# Check checkout starts and first payments

DSA Studio’s pricing page labels paid tiers as demos. Its telemetry issue asks for a checkout fixture that covers retries and opt-out. Use this local model to check the two counters before wiring them to a live billing provider. [Telemetry request](https://github.com/KanishJebaMathewM/DSA_Studio/issues/112) · [Pricing source](https://github.com/KanishJebaMathewM/DSA_Studio/blob/465600426cd10240420c43bb2a4a4f1b55739f15/src/routes/pricing.tsx#L126-L132).

## Run the fixture

Run from the repository root with Python 3 and its bundled SQLite module.

~~~sh
python3 -I examples/checkout-metrics.py
~~~

The [fixture](checkout-metrics.py) uses fictional checkout IDs in an in-memory database. It prints two aggregate counters for ten test cases. It makes no network requests and uses no email, URLs, or payment details as inputs.

| Counter | Source |
| --- | --- |
| `checkout_started` | One stored live checkout intent in the selected interval for which analytics is permitted. |
| `payment_confirmed` | One of those same intents with a linked live, verified first positive payment by the reporting cutoff. |

The fixture takes checkout IDs and payment outcomes from backend records. A browser demo supplies neither. It covers a receipt arriving before its checkout is stored, replayed records, sandbox data, ineligible receipts, and analytics opt-out or withdrawal. A checkout belongs to the interval in which it started. A payment that settles later counts toward that original cohort once the reporting cutoff includes it. Both interval end and cutoff are exclusive.

## Use it with real checkout

Start with the checkout ID your server saves when it creates the hosted attempt. Read the first positive payment from the billing records your server has already verified and reconciled. Use the same stable checkout ID on both records so the count remains one even if multiple notices arrive. Apply the current analytics choice before reporting the metrics. Test provider verification, entitlement changes, and event validation at the telemetry endpoint in the application. [Billing work](https://github.com/KanishJebaMathewM/DSA_Studio/issues/109).

If you use Betterloop to display the results, publish the two consented milestones once per eligible checkout. For a trial with a single cohort, compare the totals for its two events with the backend counts. [Betterloop custom event counts](https://betterloopai.com/docs/analytics#custom-event-counts).
