# Test enquiry retries before connecting a live inbox

An enquiry form can time out after a provider accepts its notification. Use a stable reference for each enquiry. Save the enquiry and its reply draft together, then look up the delivery by that reference when its status is uncertain. [AWS guidance on transactional outboxes](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html).

## Run the local exercise

The exercise uses Python, a local in-memory SQLite database and a fictional notification provider. No account or network connection is needed. Run it from the repository root. [Python example](enquiry-retry.py).

```sh
python3 -I examples/enquiry-retry.py -v
```

All five checks should pass.

- Send the same enquiry twice with the same reference. One enquiry and one draft are stored.
- Change the text under that reference. The saved enquiry is preserved.
- Try delivery before approval. The provider receives zero attempts.
- Have the provider accept the message and then time out. Reconciliation finds the receipt and saves the accepted state after one send attempt.
- Reconcile without a receipt. The delivery stays unknown for review.

## Keep an enquiry through an SMTP outage

Save the enquiry and its notification state in your existing private database before starting SMTP. Retry after a timeout before the server greets you, or after an explicit temporary rejection. If the connection drops after the message was sent and before the final acknowledgement, retain the enquiry and check the mail logs or staff inbox using its stable Message-ID before deciding whether to resend. A 250 response after DATA confirms that the server accepted the message for delivery. Verify inbox delivery separately. [SMTP replies and retries](https://www.rfc-editor.org/rfc/rfc5321.html#section-4.5.4.1) · [SMTP delivery responsibilities](https://www.rfc-editor.org/rfc/rfc5321.html#section-6.1).

Run the [SMTP recovery exercise](smtp-enquiry-recovery.py) with Python 3.10 or newer and SQLite 3.35 or newer. It writes fictional messages to a temporary SQLite file and sends only to a fake SMTP server bound to loopback.

```sh
python3 -I examples/smtp-enquiry-recovery.py -v
```

The four checks cover a connection that opens without greeting, recovery with a new database connection, a temporary `451` reply after DATA, a missing acknowledgement after acceptance, and keeping one enquiry on a repeated request. In staging, use a test inbox and confirm staff can find the saved message while notifications are down. When the first attempt never reached SMTP, the same test should show one notification after recovery.

### A real contact-form recovery check

Tiledash’s maintainer reported two lost enquiries after SMTP failed. On December 22, 2026, the maintainer reported that the fix on `main` saves each message before attempting mail. In the failing-mail test, staff could still find the saved message with an unsent notification status. The fix was still awaiting release when the maintainer reported eight passing contact-form tests. [Tiledash’s report](https://github.com/tiledash/tiledash/issues/48#issuecomment-7939228635).

For your own staging check, submit one fictional enquiry while the test mail server stalls before its greeting. Confirm one saved reference with a pending notification. Restore mail, retry that notification through your staging retry path, and confirm one receipt for the same reference in the test inbox.

## Reject blank required text

Native `required` catches an empty input. A name that contains only spaces or a message that contains only line breaks can still pass that check. For a required text input or textarea, use `value.trim() === ''` to decide whether its content is missing. Run the check before constructing the request. Show the field’s error, focus the first invalid control and preserve every answer the visitor entered. [MDN on required fields](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/required).

Download and open the [standalone browser check](required-enquiry-text.html). Enter only whitespace in Name and Message, with a valid example email. The check should flag both fields and focus Name. Enter a real test name, keep Message blank, and check that focus moves to Message. Then enter a multiline message and check that the captured values preserve its whitespace and line breaks. Optional Notes can be blank.

Repeat the same cases in your editor preview and generated site with the delivery request intercepted. Require zero delivery attempts for either blank required field and one attempt for the completed form. Apply the same rule at your receiving endpoint if it accepts native submissions. [W3C form notifications](https://www.w3.org/WAI/tutorials/forms/notifications/).

## Test the contact form with JavaScript off

If the form already uses Web3Forms, set `action="https://api.web3forms.com/submit"` and `method="post"`. Keep the named fields and honeypot. Render the existing public access key and an absolute HTTPS thank-you URL on the same site as hidden `access_key` and `redirect` fields. If a script also submits the form, send `FormData` or JSON and omit `redirect` so the script can read the JSON result. [Web3Forms native form and redirects](https://docs.web3forms.com/getting-started/customizations/redirection) · [Submission responses](https://docs.web3forms.com/getting-started/api-reference).

If your site sets `form-action 'self'`, add `https://api.web3forms.com` to the contact page’s policy. Check the header the browser actually receives. Use a test inbox and fictional details to run these checks.

1. Disable JavaScript, reload the form and submit a valid enquiry. Check for one POST, one receipt in the test inbox, and a thank-you URL without enquiry details. Reloading that URL should create zero additional submissions.
2. Leave a required field empty. The browser should stay on the form and make zero POSTs.
3. Test a rejected submission with your fixture or test provider. The provider shows an error and the thank-you page stays unopened. Keep an alternate contact option on your form.

For errors that need to preserve the fields on the same page, use a same-origin POST with a delivery service approved for server requests. Serve the error with the entered values safely rendered, return `Cache-Control: no-store` on responses, and redirect only after the provider confirms acceptance. Web3Forms requires an active paid subscription and an IP on its server safelist for that path. Check your actual provider record or test inbox for delivery. [Web3Forms server requirements](https://docs.web3forms.com/getting-started/troubleshooting#403-this-method-is-not-allowed).

## Check an email-only form

If your site sends the enquiry to a staff inbox without keeping an application record, run eight checks with a recording mail provider. This exercise uses Node.js 20 or later and fictional addresses. It makes no network calls. [Email-only example](email-only-enquiry.mjs).

```sh
node --test examples/email-only-enquiry.mjs
```

The checks cover field errors, honeypot and rate-limit decisions, and valid entries with a configured sender and a fixed staff inbox. The visitor's address goes in Reply-To. They also cover provider failure, a lost acknowledgement followed by a retry and an edit under an already accepted key. Keep your rate-limit counters separate from the enquiry. Exclude contact details and message bodies from logs.

Retain the same form values and request key on an uncertain result. Retry the identical message within Resend's 24-hour idempotency window. Use a new key when the visitor intentionally sends a changed enquiry. After the window expires, check the provider or staff inbox before resending. Show a confirmation when the provider accepts the request. Check actual delivery in the test inbox. [Resend retry behaviour](https://resend.com/docs/dashboard/emails/idempotency-keys).

Place the WhatsApp link outside the form so it works when the form is invalid or the email provider is unavailable. For a wiring check, use `https://wa.me/12025550114?text=Hello%2C%20I%27d%20like%20to%20ask%20a%20question.` with the example number. Confirm the link contains the expected digits and generic greeting. In a test using a number you control, check that the greeting opens without submitting the form. [WhatsApp click to chat](https://faq.whatsapp.com/5913398998672934/).

## Check a private quote intake

Put a standalone quote form on the main site so a visitor can ask about a job before making a cart. Before sending an owner notification, save the enquiry and one pending notice together. Use a stable submission key for retries and return an opaque receipt. Keep the customer's contact permission and permission to share their details as separate choices. A D1 batch can save the two related records in one transaction. [Cloudflare D1 batch operations](https://developers.cloudflare.com/d1/worker-api/d1-database/#batch).

Run the [fictional intake exercise](referral-intake-check.py) with Python 3.10 or later. It uses SQLite in memory and a simulated notification failure.

```sh
python3 -I examples/referral-intake-check.py -v
```

The seven checks cover missing contact permission, a blank submission key, duplicate taps, separate sharing permission, a changed request using the old key, an unavailable notification service, and rollback if the pending notice cannot be stored. In a site preview, submit one labeled fictional request with sharing off and confirm the receipt, one private inbox row and one owner notification in a test inbox. Repeat with notification delivery disabled and check that the saved request and pending notice remain visible to staff. Exercise the existing cart with the site's checkout test tools. Keep provider dispatch off while the owner reviews the sharing rules.

## Try the workflow in a browser

Open the sample, run the fictional enquiry and choose Replay. Check that you still see one record and one reply draft awaiting approval. [Try the sample handoff](https://aiyourwork.chat/guides/lead-follow-up-for-service-companies?utm_source=github&utm_medium=readme&utm_campaign=lead-follow-up-demo-en#sample-enquiry).

To request a review, describe one form, where an enquiry should go, and how the team confirms delivery. The form opens with Lead capture & follow-up selected and asks before sending your details. [Request a contact-form review](https://aiyourwork.chat/services?utm_source=aiyourwork&utm_medium=guide&utm_campaign=lead-follow-up-demo-en&utm_content=enquiry-native-contact#implementation-request).

If the operator prices jobs by hand, start with the [two-week quote pilot workbook](quote-pilot.md) to measure first contact, quote and win outcomes before choosing what to automate.
