# Compare two MCP note backends on the same files

Use a fictional Markdown note and a two-row CSV to check search, a small edit and access revocation before moving a knowledge base. Download or copy the contents of [pilot-notes.md](plainer-note-backend-comparison/pilot-notes.md) and [pilot-status.csv](plainer-note-backend-comparison/pilot-status.csv). Use the same bytes in each candidate.

## Check the same four things in each backend

1. Search for **cobalt lantern rehearsal** and reopen the matching note. The phrase is inside `pilot-notes.md` and the CSV should be absent from the result. For a local Git comparison, add and commit the sample files to a scratch repository and run `git grep -ni 'cobalt lantern rehearsal'`.
2. With a read grant, verify that the connection can open the note and cannot change it. With separate edit access, check **Confirm that the checklist survives export**. The note should differ by one checkbox marker.
3. Change **Invite pilot** from **Proposed** to **Accepted**. Reopen the data and confirm **Archive notes** still says **Queued**.
4. Disconnect an approved client in the provider’s settings. Retry a read from that client and verify that access is denied.

## Run it with Plainer

1. Open the [Plainer setup for Claude Code](https://plainer.app/connections?client=claude-code&utm_source=github&utm_medium=readme&utm_campaign=plainer-note-backend-comparison). Use a test workspace or distinctive filenames. Approve **Edit files** to seed the samples. Call `create_file` with `format: "md"` for the note and `format: "csv"` for the table. Start with the revision from `list_files`, then use the returned revision for the second creation.
2. Make a separate **Read files** connection, or disconnect and reconnect with read access. Use `list_files` with `{"content_query":"cobalt lantern rehearsal"}` to find the note, then `read_file` with the returned `file_id`. The file list returns metadata and the read returns the note. The read grant offers `list_files` and `read_file`.
3. Use an **Edit files** grant for the changes. Read the current note and table before editing. Use `update_file` with `edits` for the checkbox. For the table, `read_file` returns the field keys and `record_id` values in its JSON content. Use the record ID for **Invite pilot** in `update_file.records` and send the new status using the actual field key. Reopen both and compare them with the samples.
4. On **Connections**, disconnect the test client and retry the read. [Plainer file skill](https://plainer.app/skills/plainer-files/SKILL.md)

## Inside the Box callback

Inside the Box normally registers `<FRONTEND_URL>/api/backend/mcp-servers/oauth/callback`. Plainer’s live registration returned HTTP 400 for the documented hosted example origin. The pinned Inside the Box client completed consent and token exchange in a disposable Plainer workspace with the separately configured manual loopback mode. It found the note, retained both edits and lost access after revocation. To run the comparison against live Plainer, use the Claude Code setup above. [Inside the Box OAuth configuration](https://github.com/AlexandreDeMoura/inside-the-box/blob/febfac5a0672e08d44c22eef1388b709d8a872f0/docs/content/deploy/mcp-servers/authentication.mdx) · [Catalog configuration](https://github.com/AlexandreDeMoura/inside-the-box/blob/febfac5a0672e08d44c22eef1388b709d8a872f0/docs/content/deploy/mcp-servers/catalog.mdx)
