"""Exercise a local draft-only review with fictional data."""

import unittest


LEAD = {
    "workspace": "studio",
    "stage": "proposal",
    "next_step": "ask about a brief review call",
    "email": "lead@example.invalid",
    "internal_note": "Only the assigned team can see this.",
}


class DraftReview:
    def __init__(self, provider):
        self.provider = provider
        self.text = None
        self.outcomes = []

    def generate(self, lead, workspace, may_draft):
        if workspace != lead["workspace"] or not may_draft:
            self.text = None
            self.outcomes.append("permission_denied")
            return

        context = {key: lead[key] for key in ("stage", "next_step") if lead.get(key)}
        try:
            suggested_text = self.provider(context)
        except TimeoutError:
            self.outcomes.append("provider_timeout")
            return

        self.text = suggested_text
        self.outcomes.append("draft_ready")

    def edit(self, text):
        self.text = text

    def copy(self):
        return self.text

    def discard(self):
        self.text = None


class DraftChecks(unittest.TestCase):
    def setUp(self):
        self.lead = LEAD.copy()
        self.provider_calls = []
        self.draft = DraftReview(self.suggest)

    def suggest(self, context):
        self.provider_calls.append(context)
        if "next_step" not in context:
            return "What would you like to follow up on?"
        return "Would you have time for a brief review call?"

    def test_sends_only_selected_context(self):
        self.draft.generate(self.lead, "studio", True)
        self.assertEqual(self.provider_calls, [{
            "stage": "proposal",
            "next_step": "ask about a brief review call",
        }])
        self.assertEqual(self.draft.copy(), "Would you have time for a brief review call?")
        self.assertEqual(self.draft.outcomes, ["draft_ready"])

    def test_does_not_fill_in_missing_context(self):
        del self.lead["next_step"]
        self.draft.generate(self.lead, "studio", True)
        self.assertEqual(self.provider_calls, [{"stage": "proposal"}])
        self.assertEqual(self.draft.copy(), "What would you like to follow up on?")

    def test_denies_other_workspaces_and_users_without_draft_access(self):
        self.draft.generate(self.lead, "another-workspace", True)
        self.draft.generate(self.lead, "studio", False)
        self.assertEqual(self.provider_calls, [])
        self.assertIsNone(self.draft.copy())
        self.assertEqual(self.draft.outcomes, ["permission_denied", "permission_denied"])

    def test_rechecks_permission_on_regeneration(self):
        self.draft.generate(self.lead, "studio", True)
        self.draft.edit("Edited by the lead owner.")
        self.draft.generate(self.lead, "studio", False)
        self.assertEqual(len(self.provider_calls), 1)
        self.assertIsNone(self.draft.copy())
        self.assertEqual(self.draft.outcomes, ["draft_ready", "permission_denied"])

    def test_edit_copy_regenerate_and_discard_leave_the_lead_intact(self):
        self.draft.generate(self.lead, "studio", True)
        self.draft.edit("Are you free to review the proposal?")
        self.assertEqual(self.draft.copy(), "Are you free to review the proposal?")
        self.draft.generate(self.lead, "studio", True)
        self.assertEqual(self.draft.copy(), "Would you have time for a brief review call?")
        self.draft.discard()
        self.assertIsNone(self.draft.copy())
        self.assertEqual(self.lead, LEAD)

    def test_provider_timeout_keeps_edits_and_records_only_the_outcome(self):
        def timeout(_context):
            raise TimeoutError("Fictional detail excluded from the outcome record")

        self.draft.provider = timeout
        self.draft.edit("Ready for a human to review.")
        self.draft.generate(self.lead, "studio", True)
        self.assertEqual(self.draft.copy(), "Ready for a human to review.")
        self.assertEqual(self.draft.outcomes, ["provider_timeout"])
        self.assertEqual(self.lead, LEAD)


if __name__ == "__main__":
    unittest.main(verbosity=2)
