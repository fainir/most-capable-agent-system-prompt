# Review a CRM follow-up draft

RevDesk’s lead follow-up request calls for permission-checked context, editable drafts and restrained telemetry. This local fixture gives the team a starting point for the staging checks. [Maintainer request](https://github.com/Devrajj-Singh/revdesk/issues/24).

```sh
python3 -I examples/revdesk-draft-review.py
```

The fictional lead has a proposal stage and a suggested next step. Its budget and timing are unknown. A person with permission to draft can ask about a brief review call. The provider gets only the stage and suggested next step.

| Staging case | Expected result |
|---|---|
| A permitted user drafts a follow-up | Provider input contains the two selected fields. The draft asks about a call and leaves budget and timing open. |
| A user lacks draft permission or belongs to a different workspace | The request stops before the provider call. Recheck permission on regeneration and clear the preview if access was revoked. |
| The next step is missing | The provider receives the stage alone. The preview asks what to follow up on. |
| The user edits, copies, regenerates or discards | Only the draft changes. No message goes out and the CRM lead remains unchanged. |
| The provider times out after a user edit | The edit remains available for copy. The failure record contains its outcome code. |

Swap the fictional provider for the staging adapter when integrating this check. Inspect the actual provider request, the CRM record and delivery activity separately. Use fictional lead data throughout. [Review an implementation with AI Your Work](https://aiyourwork.chat/services?utm_source=github&utm_medium=guide&utm_campaign=revdesk-draft-review#implementation-request).
