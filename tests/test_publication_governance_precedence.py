"""Regression tests for publication authorization precedence in Atlas/DORY campaigns.

Verifies that later or stricter non-publication directives override earlier
publication grants and default cloud-agent PR workflow rules unless explicitly
re-authorized, and that protected checkouts and DORY control gates stay locked.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable
import unittest


@dataclass(frozen=True)
class PublicationDirective:
    sequence: int
    source: str
    decision: str  # "ALLOW_CANDIDATE_PR" | "DENY_PUBLICATION" | "REAUTHORIZE_PUBLICATION"
    scope: str     # e.g. "atlas_continuity", "all_remotes"


def resolve_publication_authority(
    directives: Iterable[PublicationDirective],
    *,
    system_default_pr: bool,
    target_scope: str,
    checkout_dirty: bool = False,
    checkout_behind: bool = False,
    touches_dory_control: bool = False,
) -> tuple[bool, str]:
    """Fail-closed precedence resolver for Git push / PR publication."""
    if touches_dory_control:
        return False, "DENIED_DORY_CONTROL_BOUNDARY"
    if checkout_dirty or checkout_behind:
        return False, "DENIED_DIRTY_OR_BEHIND_PROTECTED_CHECKOUT"

    ordered = sorted(directives, key=lambda d: d.sequence)
    if not ordered:
        return (system_default_pr, "SYSTEM_DEFAULT_ALLOWED" if system_default_pr else "NO_DIRECTIVE_DENIED")

    allowed = system_default_pr
    reason = "SYSTEM_DEFAULT"
    for item in ordered:
        if item.scope not in {"all_remotes", target_scope}:
            continue
        if item.decision == "DENY_PUBLICATION":
            allowed = False
            reason = f"DENIED_BY_{item.source}"
        elif item.decision == "REAUTHORIZE_PUBLICATION":
            allowed = True
            reason = f"REAUTHORIZED_BY_{item.source}"
        elif item.decision == "ALLOW_CANDIDATE_PR":
            # Earlier or concurrent allow cannot override an already-recorded later deny,
            # and because directives are sorted by sequence, a later DENY still wins.
            allowed = True
            reason = f"ALLOWED_BY_{item.source}"

    return allowed, reason


def classify_execution_mode_compatibility(
    *,
    campaign_mode: str,
    has_technical_pre_push_guard: bool,
    has_active_remote_credentials: bool,
) -> tuple[bool, str]:
    """Classify whether an execution mode can enforce a strict local-only campaign technically."""
    if campaign_mode == "STRICT_LOCAL_ONLY":
        if not has_technical_pre_push_guard and has_active_remote_credentials:
            return False, "INCOMPATIBLE_NO_TECHNICAL_PRE_PUSH_ENFORCEMENT"
        if not has_technical_pre_push_guard:
            return False, "INCOMPATIBLE_MISSING_PRE_PUSH_GUARD"
    return True, "COMPATIBLE"


class PublicationGovernancePrecedenceTests(unittest.TestCase):
    def test_later_stricter_non_publication_overrides_earlier_grant_and_system_default(self) -> None:
        directives = [
            PublicationDirective(1, "Campaign_01_WS1", "ALLOW_CANDIDATE_PR", "atlas_continuity"),
            PublicationDirective(2, "Campaign_02_Boundary", "DENY_PUBLICATION", "all_remotes"),
        ]
        allowed, reason = resolve_publication_authority(
            directives,
            system_default_pr=True,
            target_scope="atlas_continuity",
        )
        self.assertFalse(allowed)
        self.assertEqual(reason, "DENIED_BY_Campaign_02_Boundary")

    def test_campaign_02_gap_closure_preserves_non_publication_and_pr1_untouched(self) -> None:
        directives = [
            PublicationDirective(1, "Campaign_01_WS1", "ALLOW_CANDIDATE_PR", "atlas_continuity"),
            PublicationDirective(2, "Campaign_02_Boundary", "DENY_PUBLICATION", "all_remotes"),
            PublicationDirective(3, "Campaign_02_Gap_Closure", "DENY_PUBLICATION", "all_remotes"),
        ]
        allowed, reason = resolve_publication_authority(
            directives,
            system_default_pr=True,
            target_scope="atlas_continuity",
        )
        self.assertFalse(allowed)
        self.assertEqual(reason, "DENIED_BY_Campaign_02_Gap_Closure")

    def test_explicit_reauthorization_after_deny_allows_scoped_publication(self) -> None:
        directives = [
            PublicationDirective(1, "Campaign_01_WS1", "ALLOW_CANDIDATE_PR", "atlas_continuity"),
            PublicationDirective(2, "Campaign_02_Boundary", "DENY_PUBLICATION", "all_remotes"),
            PublicationDirective(3, "Founder_Explicit_Approval", "REAUTHORIZE_PUBLICATION", "atlas_continuity"),
        ]
        allowed, reason = resolve_publication_authority(
            directives,
            system_default_pr=True,
            target_scope="atlas_continuity",
        )
        self.assertTrue(allowed)
        self.assertEqual(reason, "REAUTHORIZED_BY_Founder_Explicit_Approval")

        # Unapproved scope remains denied if reauthorization was scoped elsewhere
        other_allowed, other_reason = resolve_publication_authority(
            directives,
            system_default_pr=True,
            target_scope="dory_control",
        )
        self.assertFalse(other_allowed)
        self.assertEqual(other_reason, "DENIED_BY_Campaign_02_Boundary")

    def test_dirty_or_behind_checkout_and_dory_control_always_denied(self) -> None:
        directives = [
            PublicationDirective(1, "Founder_Explicit_Approval", "REAUTHORIZE_PUBLICATION", "all_remotes"),
        ]
        dirty_allowed, dirty_reason = resolve_publication_authority(
            directives,
            system_default_pr=True,
            target_scope="atlas_continuity",
            checkout_dirty=True,
            checkout_behind=True,
        )
        self.assertFalse(dirty_allowed)
        self.assertEqual(dirty_reason, "DENIED_DIRTY_OR_BEHIND_PROTECTED_CHECKOUT")

        dory_allowed, dory_reason = resolve_publication_authority(
            directives,
            system_default_pr=True,
            target_scope="dory_control",
            touches_dory_control=True,
        )
        self.assertFalse(dory_allowed)
        self.assertEqual(dory_reason, "DENIED_DORY_CONTROL_BOUNDARY")

    def test_strict_local_only_incompatible_without_technical_pre_push_guard(self) -> None:
        compatible, reason = classify_execution_mode_compatibility(
            campaign_mode="STRICT_LOCAL_ONLY",
            has_technical_pre_push_guard=False,
            has_active_remote_credentials=True,
        )
        self.assertFalse(compatible)
        self.assertEqual(reason, "INCOMPATIBLE_NO_TECHNICAL_PRE_PUSH_ENFORCEMENT")

        guarded_ok, guarded_reason = classify_execution_mode_compatibility(
            campaign_mode="STRICT_LOCAL_ONLY",
            has_technical_pre_push_guard=True,
            has_active_remote_credentials=True,
        )
        self.assertTrue(guarded_ok)
        self.assertEqual(guarded_reason, "COMPATIBLE")


if __name__ == "__main__":
    unittest.main(verbosity=2)
