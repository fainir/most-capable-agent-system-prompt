# Try a stepped waitlist and contact form

Clone the repository with Git and start the demo server with Python 3. The form uses fictional details and a simulated receipt. [Demo source](stepped-enquiry-demo.html).

~~~sh
git clone --depth 1 https://github.com/fainir/most-capable-agent-system-prompt.git
cd most-capable-agent-system-prompt
python3 -m http.server --bind 127.0.0.1 --directory examples 8000
~~~

Add the query parameter retry=1 for a failed first receipt and a successful retry. [Open the local prototype](http://127.0.0.1:8000/stepped-enquiry-demo.html).

## Compare the two paths

| Path | First choice | Second step | Reply |
|---|---|---|---|
| Waitlist | Role | Main problem | Name, email and privacy acknowledgement. Product updates are optional. |
| Contact | Topic | Message | Name, email and privacy acknowledgement. Product updates are optional. |

Back restores the previous choice. A refresh restores the category choices and the confirmed category steps from that tab. Reply details and the contact message stay in the form through Back and retry. A reload restores only the categorical draft. A simulated acceptance clears the saved choices and the form. The browser emits the fixed event, flow and step names, which an existing analytics integration can map to its own approved events. [W3C multi-page forms](https://www.w3.org/WAI/tutorials/forms/multi-page/).

## Adapt the current LeaseMate intake

Both published pages serve a single form. The waitlist starts with name and email, while the contact form also asks for phone, role and message. The waitlist validation requires a name and privacy acknowledgement. The submit handler checks Turnstile, uses a submission ID, and emits its signup event after an accepted response. Keep that receipt as the conversion event. [Waitlist](https://leasemate.singletonsd.com/waitlist/) · [Contact](https://leasemate.singletonsd.com/contact/) · [Pinned waitlist schema](https://github.com/singleton-sd/leasemate-marketing/blob/bd5ee5898a000f524506a2f18e7b3400aea05f45/src/lib/waitlist-form-schema.ts#L22) · [Pinned submit handler](https://github.com/singleton-sd/leasemate-marketing/blob/bd5ee5898a000f524506a2f18e7b3400aea05f45/src/components/WaitlistFormIsland.tsx#L150).

Start with category progress in the current tab. If the team decides to retain draft progress server-side, use an expiring random draft ID and the fixed role, topic or problem values. Send an invite request when the visitor chooses to submit it with the existing privacy acknowledgement. Keep optional product updates as their own choice. If the new plan makes name optional, update the frontend and its receiving contract together. [Collection notice guidance](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-5-app-5-notification-of-the-collection-of-personal-information).

For the comparison, keep the same definition of accepted submission in both versions. Use the configured analytics service to count first views, completed steps and accepted receipts separately by form and variant. Configure those counts in Umami if that is the service used for the pilot. Define abandonment as a start without an accepted receipt after the same time window in each version. Keep contact fields, messages and draft IDs out of analytics payloads.

## Staging checks

Run the adapter against a disposable intake receiver with fictional details before switching the public form.

| Try this in staging | Expected result |
|---|---|
| Select a role or topic, reload before Continue, then take the next step. | The selected option returns at the same step. The completion event starts when Continue succeeds. |
| Fill the reply fields and submit with the privacy acknowledgement unchecked. | The form keeps the values and the receiver gets zero requests. |
| Submit the invite or enquiry with acknowledgement and a valid Turnstile token. Leave product updates unchecked. | The receiver saves one request with the current consent text version, matching attribution, and marketing opt-in false. One acceptance event follows the stored receipt. |
| Have the receiver accept the request while the response is lost. Retry with the same answers and a fresh Turnstile token. | The submitted request ID stays the same. The receiver has one saved row and the form confirms the result after the retry. |
| Complete a tagged path and compare intake data with the stage events. | The intake keeps its approved attribution. The stage events carry the variant, form and fixed step names without contact text. |

Use the same collection window and the same definition of acceptance for both variants. [LeaseMate request](https://github.com/singleton-sd/leasemate-marketing/issues/38).
