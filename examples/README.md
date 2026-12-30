# Practice tasks and examples

Small, self-contained exercises. Each one gives your agent something concrete to do and a way to prove it worked. Back to [the prompt](../README.md).

- [Check your agent's work](../README.md#check-your-agents-work)
- [Websites, analytics and launches](../README.md#websites-analytics-and-launches)
- [Enquiries, quotes and follow-up](../README.md#enquiries-quotes-and-follow-up)
- [Notes and planning in Plainer](../README.md#notes-and-planning-in-plainer)
- [Games, video and phones](../README.md#games-video-and-phones)
- [Coding interview practice](../README.md#coding-interview-practice)
- [Links and reading](../README.md#links-and-reading)

## Check your agent's work

**Start here.** [Clean up a six-row CSV](csv-exact-row-check.md) and check that the three expected rows are in order. [Download both CSV exercises](https://github.com/fainir/most-capable-agent-system-prompt/releases/download/csv-practice-2026-12-15/csv-practice.zip).

In a new project folder, paste the system prompt into your coding agent. Then [try a six-row CSV cleanup](csv-exact-row-check.md) as its first task. The exercise gives the agent a concrete output to verify before it calls the task done.

Once that check passes, [try a second export in a fresh session](csv-exact-row-check.md#second-export). It adds a blank status and checks that the row is kept for review.

[Check a release note with Agent Harness](https://github.com/fainir/agent-harness/blob/main/examples/release-notes-check.md). Start with a missing line and a check that exits with status `1`. Add the line, verify that the same check exits with `0`, and try a different release note in a fresh session.

[Try a two-branch handoff with Standup](https://github.com/fainir/standup#try-two-branches-with-local-output). Copy the sample shell block and insert `git log --oneline main` just before the `npx` line. The log omits the unmerged invoice export. Standup's local summary puts the export under **Yesterday** and the totals check under **Today**.

[Find the buttons that cannot be pressed](plainer-toolbar-hit-test.md). A button can look fine while its neighbor gets the tap, and an agent that clicks from a script does not notice. Run one script on your own page to list them.

[Check a cart quantity change with a coding agent](cart-quantity-check.md). Run eight checks against the same fictional change, then compare the diff and test output.

[Catch inflated order counts in a SQL report](sql-order-count.md). Run the SQLite tests, fix the count, and confirm that the report keeps orders with no line items and customers with no orders.

[Check a weekly session report](weekly-session-report.md). Run a fictional week of room starts, joins, recorded stays, and returning members before adding a dashboard.

[Check a password verifier with a coding agent](password-verification.md). Run three fictional cases and prove the test fails when the verifier accepts every input.

[Check how extra reads affect an R2 archive bill](r2-read-cost-check.md). Double read requests and retrieved data for the same archive, then verify which storage class costs less under both published Standard rates.

[Trace a human approval before the agent continues](https://www.humanindaloopai.com/self-host/from-agent-guide). In this simulated Human in da Loop example, an agent waits for a decision on a refund outside the 30-day window. Check that the reviewer’s store-credit choice and the `answered` status reach the agent. The guide opens before sign-in and links to the installer for a local run.

[Check a read permission with a fictional account](https://github.com/fainir/account-access#try-one-permission-in-a-controlled-demo). The local demo returns `COMPLETED` for the balance summary and `DENIED` for the details request, with zero extra provider reads. Repeat from a fresh terminal to start with a new fictional account.

### Try a prompt regression offline

Would a parser that expects exactly `ok` accept `OK.`? [Run the RegressGuard quick start](https://github.com/fainir/regressguard#quick-start) with Python 3.11 or later. The saved baseline passes all three cases. The changed replies fail two and exit with status `1`. In the second failure, `555-867-5309` becomes `Sure! Try (555) 867-5309.`, which breaks the required dashed format. Both runs use a local stub without an API key.

Try the [free Python interview question in your browser](https://hiredin60.com/lessons/117/?utm_source=github&utm_medium=readme&utm_campaign=coding-agent-ai-code-practice). Predict the result, then reveal the counterexample to an AI edit that sorts the items. The [54-second walkthrough](https://youtu.be/frJjFcm0njk) shows the same case.

## Websites, analytics and launches

**Try a pre-launch website check.** The demo site served the page over both HTTP and HTTPS. [Run the free check on your public URL](https://betterloopai.com/check/from-agent-readme) without signing up. Pick one finding to verify and fix. After publishing the change, choose **Recheck this page** in the completed report to read the live page again. [Watch the 30-second redirect walkthrough](https://github.com/fainir#two-things-i-built-and-tested).

For a weekly recheck of that page, enter your email under **Email me this report and re-check my site every week** and select **Email me**. The first email links to the report. Later updates show what changed and the top fix, when there is one. Each email has a one-click unsubscribe.

If `/docs` redirects to `/docs/` and `/docs/` is the intended search URL, check the full `/docs` address. If the report flags a canonical redirect, use the final HTTP 200 URL in the canonical tag, sitemap and matching `hreflang` links.

For a GitHub Pages project under a repository path, [verify the share image after deployment](betterloop-two-site-review.md#github-pages-share-preview).

For a streaming React page, [check the Open Graph tags in the HTTP response](betterloop-two-site-review.md#react-streaming-share-preview).

For a bilingual cutover, verify the localized pages and old-host redirects before switching traffic. [Run the Astro cutover fixture](astro-bilingual-cutover.md).

For AI crawler access, save the public HTML and robots.txt, then verify any crawler visits in your CDN or server logs. [Follow the AI crawler access checklist](https://betterloopai.com/docs/ai-crawler-access?utm_source=github&utm_medium=readme&utm_campaign=mcasp-crawler-guide).

**Verify a first monitoring event.** [Run one Betterloop pageview on localhost](betterloop-first-pageview.md) with the downloadable test page in your Free project. Then install the snippet on your site and confirm its first event in Setup.

[Try a two-site release review](betterloop-two-site-review.md) before choosing a monitoring plan. You can check both homepages for free. [Betterloop Pro](https://betterloopai.com/pricing/from-readme) runs daily insights for up to five projects for US$19 a month plus applicable tax.

[Check a deployed site](https://betterloopai.com/docs/install#verify) with the same snippet, or use the pageview examples for [Vite](betterloop-first-pageview.md#count-pageviews-from-a-vite-bundle), [Astro](betterloop-first-pageview.md#send-a-first-pageview-from-astro), and [SvelteKit](betterloop-first-pageview.md#verify-sveltekit-pageviews-after-consent). Once Betterloop receives an event, [read the pageview count in Claude Code](betterloop-first-pageview.md#read-the-pageview-count-in-claude-code). With Docker Agent, [verify that your API key can list projects](https://betterloopai.com/docs/mcp/from-docker-agent).

For an analytics setting change, [verify the published tags and test rollback](published-analytics.md).

On WordPress, [set up monitoring after statistics consent](https://betterloopai.com/docs/install/from-wordpress-readme). [Open a Free project](https://betterloopai.com/signup/from-wordpress-readme) for the write key and confirm the first pageview in Setup.

**Preview an event landing page.** [Try a static English and Norwegian Bokmål example](bilingual-event-page/README.md) with a demo contact path and existing API links.

**Verify a conversion.** [Check saved contact receipts on three paths](chroma-contact-check.md), [test a booking link with analytics off and after opt-in](betterloop-portfolio-consent.md), [check inquiry and booking confirmations](betterloop-inquiry-bookings.md) after a retry, [count first payments for a checkout cohort](checkout-metrics.md), or [measure App Store clicks from your guides](betterloop-first-pageview.md#measure-app-store-clicks-from-your-guides) and compare them with Apple’s campaign downloads.

**Rehearse a subscription launch.** [Verify when a paid workspace gains, retains, and loses access](workspace-billing.md).

[Compare social posts by landing visits and WhatsApp opens](betterloop-social-post-counts.md). Try three tagged links and verify the two event counts before reading a weekly report.

## Enquiries, quotes and follow-up

**Review a CRM follow-up draft.** [Test a draft workflow with a fictional lead](revdesk-draft-review.md).

**Rehearse a quote request.** [Preview the operator handoff for a clearing or moving job](quote-pilot.md#rehearse-the-handoff-with-fictional-details).

**Choose a first automation.** [Try a Spanish browser exercise that turns one repeatable task into an editable enquiry](first-automation.md).

A small services team spending 10 hours a week on lead follow-up can capture enquiries in its CRM and draft replies for a person to approve. Start with one inbound channel and track how many drafts need edits. Run a fictional enquiry in your browser, then replay it to see how the example keeps one CRM record and one draft. [Try the sample handoff](https://aiyourwork.chat/guides/lead-follow-up-for-service-companies?utm_source=github&utm_medium=readme&utm_campaign=lead-follow-up-demo-en#sample-enquiry). [Request implementation help from AI Your Work](https://aiyourwork.chat/services?utm_source=github&utm_medium=readme&utm_campaign=agent-workflow-assessment#implementation-request).

If your enquiry form can time out, try local checks for duplicate notifications and uncertain delivery. Test whether a saved enquiry survives [an SMTP outage](enquiry-retry.md#keep-an-enquiry-through-an-smtp-outage) or run the [email-only exercises](enquiry-retry.md#check-an-email-only-form). For quote requests, [check the private intake](enquiry-retry.md#check-a-private-quote-intake) before connecting the owner inbox. Use the [stepped form prototype](stepped-enquiry.md) to test the path before submission.

[Try a named consulting enquiry](consulting-enquiry.md). Follow an offer into the form, check that retry preserves one receipt, and verify that a paused intake refuses new entries.

## Notes and planning in Plainer

**Check that a note edit survives reload.** Open [Daylight · launch notes in Plainer](https://plainer.app/demo/from-agent-guide). Add “Confirm Retry restores the controls,” reload, and check that the line is still there. To keep the edit, choose **Keep a copy** and continue to a free account. For an exported handoff, [check that both image attachments survive moving the Markdown folder](markdown-export-attachments.md).

I build Plainer. [Plainer Pro](https://plainer.app/pricing/from-agent-guide) adds a personal AI allowance. The 14-day trial requires a card. The monthly plan renews at $8 a month unless cancelled.

**Start a weekly note in Plainer.** [Open a guest workspace](https://plainer.app/try?utm_source=github&utm_medium=readme&utm_campaign=plainer-drive-chat). Choose **My week and habits**, pick a suggested answer for each of the three questions, and select **Send** each time. On a phone, tap **See my plan**. Reload the page, open **Drive**, and reopen **Weekly review and habits**. The note is saved in this browser.

On iPhone or iPad, [try a note in the browser](https://plainer.app/welcome/ipad-note?utm_source=github&utm_medium=readme&utm_campaign=plainer-ipad-agent-guide). Save one line and reopen the note from **Drive** after a reload. [Get Plainer for iPad on the App Store](https://apps.apple.com/app/plainer-notes-and-planning/id6835037562?platform=ipad). In the installed app, [follow the first-note check](https://github.com/fainir/plainer-code#try-a-note-on-iphone-or-ipad).

**Test a toolbar at 320 pixels.** [See a tap reach the wrong button](plainer-toolbar-hit-test.md), then verify Undo, Redo and Add element in the editable guest note.

**Check a meeting handoff.** [Use a fictional meeting to verify decisions, owners and due dates](plainer-meeting-notes.md) before using the prompt on team notes.

**Keep a learning-session summary.** [Reopen and update a Markdown review checklist](plainer-learning-session-summary.md) in Plainer’s guest editor.

**Preview a finished Plainer update.** [View the Ask AI conversation and saved Markdown note as a screenshot](https://plainer.app/pricing/assistant-example). The fictional studio example shows three next actions, including sending a draft Tuesday and setting aside Friday morning for feedback.

**Draft a project update in Plainer.** Open [Daylight · launch notes](https://plainer.app/demo/from-agent-guide). If the Assistant is closed, choose **Ask AI**. Enter “Draft a short pilot update. Include the release gate, what could pause invitations, and the next handoff.” Choose **Create account** in the Assistant to carry the prompt and note into a free account. When the prompt appears in the Assistant’s message box, send it using Free’s shared AI allowance. Check that the update says five of six pilot users must save and reopen a note without help.

[Test whether an assistant can undo its own edit](plainer-assistant-undo.md). Save a manual note, let the assistant create a second one, and check what survives Undo.

[Check a launch schedule in a Gantt calendar](plainer-gantt-calendar.md). Add a fictional task, move its deadline, and confirm both dates after a reload.

**Open the sample board in Plainer’s guest workspace.** Save [board-status-snapshot.md](https://raw.githubusercontent.com/fainir/plainer-code/main/examples/board-status-snapshot.md). In the [guest workspace](https://plainer.app/try?utm_source=github&utm_medium=readme&utm_campaign=mcasp-plainer-board-sample), choose **Upload files**. On a phone, choose **New** first. Find **10:00 UTC** and the next step under **Review the pilot guide**, then reload and check that the board reopens.

**Read a board snapshot in ChatGPT or Claude.** Import the fictional board into a Plainer account containing only sample files. Open [Plainer’s ChatGPT setup](https://plainer.app/connections?client=chatgpt&utm_source=github&utm_medium=readme&utm_campaign=mcasp-plainer-chatgpt) or [Plainer in the Claude Directory](https://claude.ai/directory/plainer). Make sure your chat is connected to the sample account with **Read files**, then ask for the capture time and the next step under **Review the pilot guide**. [Sample and verification steps](https://github.com/fainir/plainer-code#try-a-read-only-board-snapshot).

[Read a project note from Gemini CLI](plainer-gemini-handoff.md). Install the Plainer extension on Free, grant read access to a sample workspace, and check that the answer quotes the source note and spots a missing detail.

[Build a cited Markdown wiki with Plainer](https://github.com/fainir/plainer-code/blob/main/plugins/plainer-files/skills/plainer-static-wiki/SKILL.md#try-the-fictional-case). Use two fictional source notes to check that the compiled page cites both the current and the earlier opening rule.

[Find an answer in a linked Markdown note](https://github.com/fainir/recall#try-it-with-sample-notes). With Node.js 18+ and Recall’s 0.3.1 GitHub preview, run `review` to find the test instruction in a linked fictional note. The exercise checks that a fictional credential is masked and every sample file stays unchanged. On another day, run `handoff` to check the release owner in a different pair of notes.

[Read a project handoff through Docker MCP Toolkit](plainer-docker-handoff.md). Add Plainer to a profile from the MCP Registry, grant read access, and verify a release decision against the source note. For a board-shaped example, [import a fictional board snapshot and check that a fresh client read sees a later edit](https://github.com/fainir/plainer-code#try-a-read-only-board-snapshot).

[Compare two MCP note backends on the same files](plainer-note-backend-comparison.md). Search a note by a phrase, update one CSV row and confirm that revoking access blocks the next read.

## Games, video and phones

[Storyboard a 15-second browser launch ad](vidgen-browser-launch-storyboard.md). Start with three original shots, check a match cut from morning to evening, and estimate an optional render.

**Try a screen-reading task on Android.** Handy AI uses Claude and needs Android 11 or later and Accessibility permission. [Install Handy AI from Google Play](https://play.google.com/store/apps/details?id=com.claudeagent.phone&utm_source=github&utm_campaign=mcasp_handy_screen_read), then [follow the setup guide](https://gethandyai.app/#install). Open a screen with text you know and are comfortable sharing. Say or type “Read the text on this screen,” then check that Handy AI reads a line that is actually there.

### Test the first click in a browser

[Try Ahoyo’s dice starter](https://ahoyo.app/create-bot/?utm_source=github&utm_medium=readme&utm_campaign=mcasp-ahoyo-dice). Choose **Roll a six-sided die** and check that a result appears before signup. Choose **Start with a dice bot** to open signup for that starter.

[Play Enchanted Forest](https://open-world.gg/play/from-agent-guide). Choose **Tap to play** on a phone or **Start game** on desktop.

[See the first-play preview and startup check](openworld-first-play.md#play-enchanted-forest). Recover a failed Three.js load with Retry and check that the same game reaches its controls.

Can you land on a rooftop with half the usual jump height? [Remix Enchanted Forest](https://open-world.gg/play/remix-from-agent-guide), change one rule and try it. [Save your version and come back to it](openworld-first-play.md#remix-and-return-to-a-saved-game).

[Play Hangar Lake Resort](https://open-world.gg/play/resort-from-agent-guide). On a phone, turn it sideways. [See the controls and a short preview](openworld-first-play.md#play-hangar-lake-resort).

[Estimate what an AI film costs](https://vidgen.studio/ai-video-cost?utm_source=github&utm_medium=readme&utm_campaign=vidgen-film-estimate) in VidGen Studio before buying render credit.

## Coding interview practice

[Try the free React Reset exercise](https://hiredin60.com/lessons/090/#react-state-practice) to test whether a filter toggle and results badge share the same state.

If an agent uses breadth-first search on a weighted grid, its route can take the fewest moves and still cost more. In the [free weighted-maze exercise](https://hiredin60.com/lessons/154/?utm_source=github&utm_medium=readme&utm_campaign=coding-agent-readme-weighted-maze#maze-path-practice), predict both routes before revealing the answers. Use the second grid to check the same distinction on a new input.

For Git interview practice, [try the free lost-commit recovery exercise](https://hiredin60.com/lessons/159/?utm_source=github&utm_medium=readme&utm_campaign=coding-agent-readme-git-recovery#git-recovery-title). Find the commit with `git reflog --oneline` and inspect it with `git show <commit>`. Create a rescue branch with `git branch recovered-work <commit>` to keep the commit reachable while leaving your current branch and working tree intact.

[Preview the free sample PDF](https://hiredin60.com/quick-review-sample.pdf). For more Git undo and interview practice, [open the $12 Interview Quick Review Pack checkout](https://fainir.gumroad.com/l/rbzbacf?wanted=true&utm_source=github&utm_medium=readme&utm_campaign=coding-agent-readme-git-review-pack).

## Links and reading

For AI and ML news, [read MyFeed's public topic feed](https://myfeed.space/ai?utm_source=github&utm_medium=readme&utm_campaign=mcasp-ai-feed) or [add it to your RSS reader](https://myfeed.space/ai/rss.xml?utm_source=github&utm_medium=readme&utm_campaign=mcasp-ai-feed).

[Preview a sample bookmark in KeepFinding](https://keepfind.ing/save?utm_source=github&utm_medium=readme&utm_campaign=keepfinding-first-save#data=%7B%22urls%22%3A%5B%22https%3A%2F%2Fkeepfind.ing%2Fextension%3Fexample%3Dgithub-first-save%22%5D%2C%22title%22%3A%22Save%20to%20KeepFinding%20for%20Chrome%22%7D) while signed out of KeepFinding. Choose **Save link**, then **Open All saved**. Reload the list, open the Chrome save guide, and choose **Read here**. The free guest library stays available in the same browser.

To test a file upload, open [pocket-test.csv](pocket-test.csv). On desktop, choose **Download raw file**. On a phone, open **Edit and raw actions** and choose **Download**. In a signed-out browser, open [the KeepFinding guest importer](https://keepfind.ing/pocket?utm_source=github&utm_medium=readme&utm_campaign=mcasp-pocket-preview).

Select **Import your Pocket export** and choose the sample file. The preview should say **1 link · read as Pocket export**. For this test, stop at the preview. For more import checks, [verify saved dates](keepfinding-import-dates.md), [preview repeated bookmarks](keepfinding-import-dates.md#check-repeated-bookmarks), [save and reopen two bookmarks with the same title](keepfinding-import-dates.md#save-and-reopen-two-bookmarks-with-the-same-title) or [move a game asset shortlist](keepfinding-asset-shortlist.md).

**Try a working example:** [Apps and starter projects](https://nirfeinste.in/?utm_source=github&utm_medium=readme&utm_campaign=mcasp-portfolio#projects) · [Full portfolio and concepts](https://nirfeinste.in/?utm_source=github&utm_medium=readme&utm_campaign=mcasp-portfolio#portfolio) · [Open-source tools](https://nirfeinste.in/?utm_source=github&utm_medium=readme&utm_campaign=mcasp-portfolio#open-source).
