# Verify each contact path against the intake migrations

ChromaPages uses the same store for new projects, client support and general questions. Run the migrations in a disposable database to check that each route creates a single reference a staff workflow can retrieve. This exercise uses the public revision listed in the script. [Contact release criteria](https://github.com/Chromapages/ChromaWeb/issues/2).

## Run the local exercise

Use Git, Python 3 and PostgreSQL tools including initdb, pg_ctl and psql. Run from this repository's root as a regular user.

~~~sh
git clone --filter=blob:none https://github.com/Chromapages/ChromaWeb.git ../ChromaWeb
python3 -I examples/chroma-contact-check.py ../ChromaWeb
~~~

If needed, pass the PostgreSQL binary directory with **--postgres-bin**. The script starts a temporary database on a local Unix socket, applies the three pinned migrations, uses fictional messages, and shuts the database down.

- Verify which database roles can call capture and receipt lookup.
- Save and look up one matching receipt for each category. Repeat each submission using its original key.
- Retry a changed message and check that the stored original survives. The server action uses that difference to report a conflict.
- Send two identical requests at once and verify they return one reference and persist one record.
- Check that the submission path leaves the notification queue empty.

## Verify the hosted flow

Send approved fictional inquiries in the hosted preview and check the displayed reference, category and message in the authenticated staff inbox. Repeat one submission using the same attempt key. Check access with an approved client-only fixture as well. The local exercise covers the database grants and lookup. Hosted application permissions and the deployed form need their own evidence.

If your team wants help verifying the hosted flow with your test accounts, you can [request an implementation review from AI Your Work](https://aiyourwork.chat/services?utm_source=github&utm_medium=guide&utm_campaign=chroma-contact-receipts#implementation-request).
