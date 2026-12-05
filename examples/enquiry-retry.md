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

## Test the contact form with JavaScript off

If the form already uses Web3Forms, set `action="https://api.web3forms.com/submit"` and `method="post"`. Keep the named fields and honeypot. Render the existing public access key and an absolute HTTPS thank-you URL on the same site as hidden `access_key` and `redirect` fields. If a script also submits the form, send `FormData` or JSON and omit `redirect` so the script can read the JSON result. [Web3Forms native form and redirects](https://docs.web3forms.com/getting-started/customizations/redirection) · [Submission responses](https://docs.web3forms.com/getting-started/api-reference).

If your site sets `form-action 'self'`, add `https://api.web3forms.com` to the contact page’s policy. Check the header the browser actually receives. Use a test inbox and fictional details to run these checks.

1. Disable JavaScript, reload the form and submit a valid enquiry. Check for one POST, one receipt in the test inbox, and a thank-you URL without enquiry details. Reloading that URL should create zero additional submissions.
2. Leave a required field empty. The browser should stay on the form and make zero POSTs.
3. Test a rejected submission with your fixture or test provider. The provider shows an error and the thank-you page stays unopened. Keep an alternate contact option on your form.

For errors that need to preserve the fields on the same page, use a same-origin POST with a delivery service approved for server requests. Serve the error with the entered values safely rendered, return `Cache-Control: no-store` on responses, and redirect only after the provider confirms acceptance. Web3Forms requires an active paid subscription and an IP on its server safelist for that path. Check your actual provider record or test inbox for delivery. [Web3Forms server requirements](https://docs.web3forms.com/getting-started/troubleshooting#403-this-method-is-not-allowed).

## Try the workflow in a browser

Open the sample, run the fictional enquiry and choose Replay. Check that you still see one record and one reply draft awaiting approval. [Try the sample handoff](https://aiyourwork.chat/guides/lead-follow-up-for-service-companies?utm_source=github&utm_medium=readme&utm_campaign=lead-follow-up-demo-en#sample-enquiry).

To request a review, describe one form, where an enquiry should go, and how the team confirms delivery. The form opens with Lead capture & follow-up selected and asks before sending your details. [Request a contact-form review](https://aiyourwork.chat/services?utm_source=aiyourwork&utm_medium=guide&utm_campaign=lead-follow-up-demo-en&utm_content=enquiry-native-contact#implementation-request).
