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

Back restores the previous choice. A refresh restores the category choices and the confirmed category steps from that tab. Reply details and the contact message stay in the form. A simulated acceptance clears the saved choices and the form. The browser emits the fixed event, flow and step names, which an existing analytics integration can map to its own approved events. [W3C multi-page forms](https://www.w3.org/WAI/tutorials/forms/multi-page/).

## Adapt the current LeaseMate intake

Both published pages serve a single form. The waitlist starts with name and email, while the contact form also asks for phone, role and message. The waitlist validation requires a name and privacy acknowledgement. The submit handler checks Turnstile, uses a submission ID, and emits its signup event after an accepted response. Keep that receipt as the conversion event. [Waitlist](https://leasemate.singletonsd.com/waitlist/) · [Contact](https://leasemate.singletonsd.com/contact/) · [Pinned waitlist schema](https://github.com/singleton-sd/leasemate-marketing/blob/bd5ee5898a000f524506a2f18e7b3400aea05f45/src/lib/waitlist-form-schema.ts#L22) · [Pinned submit handler](https://github.com/singleton-sd/leasemate-marketing/blob/bd5ee5898a000f524506a2f18e7b3400aea05f45/src/components/WaitlistFormIsland.tsx#L150).

Start with category progress in the current tab. If the team decides to retain draft progress server-side, use an expiring random draft ID and the fixed role, topic or problem values. Send an invite request when the visitor chooses to submit it with the existing privacy acknowledgement. Keep optional product updates as their own choice. If the new plan makes name optional, update the frontend and its receiving contract together. [Collection notice guidance](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines/chapter-5-app-5-notification-of-the-collection-of-personal-information).

For the comparison, keep the same definition of accepted submission in both versions. Use the existing Umami setup to count first views, completed steps and accepted receipts separately by form and variant. Define abandonment as a start without an accepted receipt after the same time window in each version. Keep contact fields, messages and draft IDs out of analytics payloads.

The prototype tests navigation, draft recovery, consent and receipt states. Adapter verification on the team's staging copy should use its real request ID, Turnstile, attribution and acknowledgement behavior. Use the before-and-after comparison to judge conversion after release. [LeaseMate request](https://github.com/singleton-sd/leasemate-marketing/issues/38).
