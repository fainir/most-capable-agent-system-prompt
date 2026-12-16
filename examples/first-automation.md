# Try a first automation decision

[Download the browser exercise](https://github.com/fainir/most-capable-agent-system-prompt/releases/download/first-automation-2026-12-16/first-automation.html) and open the file in a browser. The exercise is in Spanish. It runs offline, and the draft lives in the current tab. [HTML source](first-automation.html) · [Agency request](https://github.com/jeffrey-lovelace/ai-agents-web/issues/9).

- Pick a task with repeatable steps, digital records and 2.5 hours a week. The result should say **Buen primer candidato** and show **130 horas al año** as the time the task takes today.
- Change the records to paper and leave the steps repeatable. The result should say **Necesita preparación**. Change the steps to variable and it should say **Todavía no**.
- Select **Preparar consulta con este resultado**. Edit the draft before copying it. In a fresh tab, **Abrir borrador de consulta** opens an empty message.

The 1- and 2-hour thresholds are example rules for triaging an initial conversation. The number shown is the weekly estimate multiplied by 52. Use the smallest repeatable step as the first pilot and confirm its result with a real example. [Form structure guidance](https://www.gov.uk/service-manual/design/form-structure).

For a site integration, copy the summary into the site's existing contact form when the visitor chooses to continue. Keep the draft out of URLs and analytics. Count a confirmed contact receipt as the conversion. On your staging site, verify that both direct and guided visitors can submit through the ordinary protected form and receive the expected receipt.

If you want help scoping a workflow, bring one example to the [AI Your Work implementation review](https://aiyourwork.chat/services#implementation-request).
