# Check a named consulting enquiry

Run the [local form](consulting-enquiry.py) with Python 3 from this repository's root. It accepts fictional enquiries on loopback and holds receipts in memory for the session.

~~~sh
python3 examples/consulting-enquiry.py
~~~

Open [the migration offer](http://127.0.0.1:8000/hire?offer=migration#enquiry) or choose another service. The form keeps the selected service, an optional budget, a timeline and a short brief. An unfamiliar or repeated offer in the URL leaves the selection blank. Submit with a fictional reply address. The server returns one receipt and keeps that reference when the same submission is retried. Launch with `--paused` to rehearse making the offers browseable while pausing intake.

## Bring the handoff into Razor Pages

Start with fixed offer IDs and labels. Resolve the incoming ID against that list. Recheck the selected offer and availability in the POST handler before saving. Bind the text fields separately and redisplay them with validation errors. Record an accepted enquiry only after the durable save. [Razor Pages binding](https://learn.microsoft.com/en-us/aspnet/core/razor-pages) · [Model validation](https://learn.microsoft.com/en-us/aspnet/core/mvc/models/validation?view=aspnetcore-11.0).

Use the site’s own consent notice, CSRF protection and spam controls when connecting production storage. The local form binds to loopback and uses a short-lived demo reference. Keep the existing email contact available while the form is staged.

Check a named offer from the home page, a mailed deep link, an invalid selection, a successful receipt, a repeated submission and a paused intake. View the same checks on a phone and with a desktop keyboard. If you want help connecting the handoff to your inbox or CRM, [request an implementation review](https://aiyourwork.chat/services?utm_source=github&utm_medium=example&utm_campaign=consulting-enquiry-handoff#implementation-request).
