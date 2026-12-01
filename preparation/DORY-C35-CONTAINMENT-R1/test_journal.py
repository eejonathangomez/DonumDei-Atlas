"""Host regression tests for the C.3.5 journal. No guest or network commands."""

import unittest

import journal


BOOT = "boot-current"
OTHER = "boot-previous"
PIN = "5e29c836aaaa5a2be00ad9c26b51468207cc2fe719212b6e30a684d41911b1bf"


def ready():
    return journal.begin(0, BOOT, BOOT, PIN, None)


class JournalTests(unittest.TestCase):
    def test_apply_order_is_firewall_before_link_up(self):
        self.assertLess(
            journal.APPLY_ORDER.index("firewall"),
            journal.APPLY_ORDER.index("rename_address_and_link_up"),
        )
        self.assertLess(
            journal.ROLLBACK_ORDER.index("link_down"),
            journal.ROLLBACK_ORDER.index("delete_firewall_only_when_permitted"),
        )

    def test_same_boot_preflight_and_manifest_pin(self):
        state = ready()
        self.assertEqual(state["phase"], "reserved")
        self.assertEqual(state["manifest_pin"], PIN)
        for exit_code, previous, current, pin, existing in (
            (1, BOOT, BOOT, PIN, None),
            (0, OTHER, BOOT, PIN, None),
            (0, BOOT, BOOT, PIN.upper(), None),
            (0, BOOT, BOOT, "abc", None),
            (0, BOOT, BOOT, PIN, "reserved"),
            (0, "", BOOT, PIN, None),
        ):
            with self.subTest(exit_code=exit_code, previous=previous, pin=pin, existing=existing):
                with self.assertRaises(journal.Refuse):
                    journal.begin(exit_code, previous, current, pin, existing)

    def test_link_up_requires_verified_firewall(self):
        state = journal.note_snapshot(ready())
        with self.assertRaises(journal.Refuse):
            journal.note_link_up(state)
        with self.assertRaises(journal.Refuse):
            journal.note_firewall_applied(state, False)
        applied = journal.note_firewall_applied(state, True)
        self.assertEqual(journal.note_link_up(applied)["phase"], "link_up")

    def test_interrupt_before_firewall_cannot_delete(self):
        stopped = journal.interrupt(journal.note_snapshot(ready()))
        self.assertEqual(stopped["phase"], "stopped")
        self.assertFalse(stopped["policy_verified"])
        self.assertEqual(journal.recover("snapshotted", live_firewall_present=False), "abandon_without_delete")
        self.assertEqual(journal.recover("snapshotted", live_firewall_present=True), "link_down_and_retain")
        with self.assertRaises(journal.Refuse):
            journal.note_firewall_deleted(stopped)

    def test_hard_kill_after_firewall_retains_until_link_down_and_match(self):
        applied = journal.note_firewall_applied(journal.note_snapshot(ready()), True)
        self.assertEqual(
            journal.recover(applied["phase"], live_firewall_present=True),
            "link_down_then_delete_only_if_unchanged",
        )
        with self.assertRaises(journal.Refuse):
            journal.confirm_link_down(applied, False)
        down = journal.confirm_link_down(applied, True)
        self.assertFalse(journal.deletion_permitted(down))
        retained = journal.note_policy_comparison(down, False)
        self.assertEqual(retained["phase"], "firewall_retained")
        self.assertFalse(journal.deletion_permitted(retained))
        with self.assertRaises(journal.Refuse):
            journal.note_firewall_deleted(retained)
        matched = journal.note_policy_comparison(down, True)
        self.assertTrue(journal.deletion_permitted(matched))
        self.assertEqual(journal.note_firewall_deleted(matched)["phase"], "rollback_complete")

    def test_acceptance_does_not_authorize_firewall_deletion(self):
        applied = journal.note_firewall_applied(journal.note_snapshot(ready()), True)
        live = journal.note_link_up(applied)
        accepted = journal.note_accepted(live, True)
        self.assertEqual(accepted["phase"], "accepted")
        self.assertFalse(journal.deletion_permitted(accepted))
        self.assertTrue(journal.gate_passed(0, BOOT, BOOT, True))
        with self.assertRaises(journal.Refuse):
            journal.gate_passed(0, OTHER, BOOT, True)
        with self.assertRaises(journal.Refuse):
            journal.note_accepted(live, False)

    def test_missing_journal_with_live_firewall_is_retained(self):
        self.assertEqual(journal.recover(None, live_firewall_present=True), "link_down_and_retain")
        self.assertEqual(journal.recover("firewall_retained", True), "do_not_delete")
        self.assertEqual(journal.recover("rollback_complete", False), "do_not_delete")
        with self.assertRaises(journal.Refuse):
            journal.recover("not-a-phase", False)

    def test_shutdown_evidence_is_explicit_and_volatile(self):
        self.assertIn("journal.json", journal.VOLATILE_EVIDENCE)
        self.assertIn("before.nft", journal.VOLATILE_EVIDENCE)


if __name__ == "__main__":
    unittest.main()
