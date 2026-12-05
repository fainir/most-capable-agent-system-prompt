# Test an assistant's Undo

When an assistant and a person edit the same workspace, check exactly what Undo restores. This two-minute exercise uses Plainer, a workspace by this repository's author. Its guest mode uses built-in guidance and saves edits in this browser.

1. In a fresh signed-out window, [open the guest workspace](https://plainer.app/try?utm_source=github&utm_medium=example&utm_campaign=plainer-assistant-undo). Choose **Take a note…**, type **Keep the original handoff notes.**, name the file **Handoff** and wait for it to save.
2. Return to **Drive** from the file navigation, open **Chat** and send `Show me around`. Check that Chat has no **Undo last change** after the reply.
3. Send `Start my own note`. Chat creates a second note and offers **Undo last change**.
4. Choose **Undo last change** and wait for it to save. Close Chat and return to **Drive**. The new note is gone. Reload, reopen **Handoff** and check that the sentence you typed is intact.

![Four live guest screens show the original note, guidance in Chat, Undo after a second note is created, and the original note reopened after reload.](plainer-assistant-undo.gif)

For your own agent, save the before state when the assistant makes a real edit. Recheck that the same change is still eligible after pending saves finish. Exercise read-only replies, no-op writes and a manual edit made after the assistant's change.

If you need more assistant capacity, [compare Free and Pro](https://plainer.app/pricing?utm_source=github&utm_medium=example&utm_campaign=plainer-assistant-undo#pricing-pro). The monthly Pro option renews at $8 after its 14-day trial unless cancelled. The trial requires a card.
