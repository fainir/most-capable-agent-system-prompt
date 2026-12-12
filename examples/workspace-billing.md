# Rehearse paid workspace access

Straude’s workspace billing issue calls for hosted checkout, renewals, cancellations and a customer portal. Run this exercise to settle when paid access begins and ends before wiring the workspace to a billing provider. [Straude’s billing request](https://github.com/ohong/straude/issues/206).

## Run the access checks

Use Python 3. Run from this repository’s root.

~~~sh
python3 -I examples/workspace-billing.py
~~~

The [fixture](workspace-billing.py) uses fictional, already reconciled billing facts. Every term states its environment explicitly. The fixture rejects invalid records, times and intervals. The proposed policy keeps access through the funded period unless an earlier approved end takes effect. It uses a start that is inclusive and an end that is exclusive.

| Scenario | Workspace result |
| --- | --- |
| Checkout returns before payment is verified | Show the current plan. An initial attempt retains Free access. |
| First paid term starts | Enable paid features from the start of the verified term. Exclude sandbox terms from live access checks. |
| Renewal fails | Keep the existing paid period. End access when it expires if payment is still unconfirmed. |
| Renewal is confirmed | Activate the new funded term at its start. |
| Cancellation is scheduled | Keep access to the end of the existing paid period. Apply an earlier end only when confirmed under the product’s policy. |

## Rehearse the rollout in staging

Use the verified customer and subscription records for the workspace. Keep the current paid period available until a future term starts. In a fictional staging workspace, confirm that the owner can open hosted checkout and the billing portal. Check that the server denies both actions for a regular member.

Stripe can deliver notifications more than once and out of order. In staging, repeat a legitimate delivery and deliver an older notification after a newer one. Confirm that reconciliation reads the current billing records and leaves the same paid term. Check the browser’s status after an unfinished checkout and again after a successful test-mode renewal. The local fixture checks access decisions from reconciled facts. The staging exercise covers provider delivery and portal behavior. [Stripe event delivery](https://docs.stripe.com/webhooks#event-delivery-behaviors) · [Stripe subscription lifecycle](https://docs.stripe.com/billing/subscriptions/webhooks#track-active-subscriptions).

If you want help implementing and testing this workflow in your sandbox, share the planned paid workspace features and renewal policy in the existing form. [Request a scoped AI Your Work review](https://aiyourwork.chat/services?utm_source=github&utm_medium=guide&utm_campaign=straude-workspace-billing#implementation-request).
