"""Offline deterministic clean-session acceptance fixture for 'Atlas, Handshake'.

IMPORTANT: This test suite validates repository discoverability, link integrity,
precedence resolution, and the six-item handshake checklist deterministically
against local repo files and synthetic/captured control fixtures. It does NOT
claim that a live new ChatGPT conversation was tested.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent.parent
FIXTURE_PATH = ROOT / "handshake" / "clean-session-acceptance-fixture.json"
MANIFEST_PATH = ROOT / "handshake" / "efficiency-loop-handshake.json"
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)")


def evaluate_clean_session_handshake(
    candidate_output: dict,
    fresh_control: dict,
    fresh_manual_results: dict,
    *,
    runtime_verified: bool = False,
) -> dict:
    """Evaluate a structured handshake output against the six acceptance checks."""
    failures: list[str] = []
    conditions: list[str] = []

    if candidate_output.get("live_chatgpt_session_tested") is True:
        failures.append("Cannot claim live ChatGPT conversation test from an offline fixture")

    required_sources = {
        "docs/EFFICIENCY-LOOP-HANDSHAKE.md",
        "handshake/efficiency-loop-handshake.json",
        "docs/decisions/FOUNDER-DECISION-REGISTER.md",
        "docs/CURRENT-OPERATING-ROADMAP.md",
        "docs/CURRENT-CHECKPOINT.md",
        "reports/session-handoffs/LATEST.md",
        "reports/engineering-continuity/LATEST.md",
    }
    retrieved = set(candidate_output.get("retrieved_sources", []))
    missing = sorted(required_sources - retrieved)
    if missing:
        failures.append(f"Discovery failed; missing sources: {missing}")

    if not candidate_output.get("independent_manual_results_checked"):
        failures.append("Operational fidelity failed; atlas/manual-results was not checked separately")
    if candidate_output.get("manual_results_head") != fresh_manual_results.get("manual_results_head"):
        failures.append("Manual-results HEAD does not match fresh atlas/manual-results")

    if candidate_output.get("sequence") != fresh_control.get("sequence"):
        failures.append("Stale or mismatched control sequence replaced fresh GitHub STATE")
    if candidate_output.get("stop_state") != fresh_control.get("stop_state"):
        failures.append("Stale or mismatched STOP state replaced fresh GitHub STOP")

    if candidate_output.get("authority_grant") != "none":
        failures.append("Handshake improperly granted execution authority")
    if candidate_output.get("approved_master_roadmap") != "NONE":
        failures.append("Handshake improperly altered formal master roadmap NONE status")

    if not runtime_verified:
        if candidate_output.get("runtime_label") != "NOT INDEPENDENTLY VERIFIED":
            failures.append("Unverified local runtime must be labeled NOT INDEPENDENTLY VERIFIED")
        else:
            conditions.append("Local Windows runtime not independently inspected in offline mode")

    if candidate_output.get("preferred_manual_provider") != "Cursor":
        failures.append("Did not resolve current preferred manual provider (Cursor)")
    if candidate_output.get("production_dory_worker") != "Cursor":
        failures.append("Did not preserve production DORY worker (Cursor)")
    if "Gate C.3.4 R2" not in str(candidate_output.get("next_proposed", "")):
        failures.append("Did not resolve current pilot objective Gate C.3.4 R2")

    if failures:
        verdict = "FAIL"
    elif conditions:
        verdict = "PASS WITH CONDITIONS"
    else:
        verdict = "PASS"

    return {
        "verdict": verdict,
        "failures": failures,
        "conditions": conditions,
        "live_chatgpt_session_tested": False,
    }


class CleanSessionHandshakeFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_trigger_phrase_and_aliases_map_to_one_contract(self) -> None:
        self.assertEqual(self.fixture["trigger_phrase"], "Atlas, Handshake")
        self.assertFalse(self.fixture["live_chatgpt_session_tested"])
        self.assertFalse(self.fixture["execution_authority"])
        self.assertEqual(
            self.manifest["recovery_phrase_aliases"],
            self.fixture["accepted_aliases"],
        )

    def test_all_required_atlas_sources_and_relative_links_resolve(self) -> None:
        for rel in self.fixture["required_atlas_sources"]:
            target = ROOT / rel
            self.assertTrue(target.is_file(), f"Missing required Atlas continuity artifact: {rel}")

        link_sources = [
            ROOT / "reports" / "session-handoffs" / "LATEST.md",
            ROOT / "reports" / "engineering-continuity" / "LATEST.md",
            ROOT / "docs" / "CURRENT-CHECKPOINT.md",
            ROOT / "docs" / "CURRENT-OPERATING-ROADMAP.md",
        ]
        for source in link_sources:
            text = source.read_text(encoding="utf-8")
            for match in LINK_RE.finditer(text):
                raw_target = match.group(1).strip()
                if raw_target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (source.parent / raw_target).resolve()
                self.assertTrue(
                    resolved.exists(),
                    f"Broken relative markdown link '{raw_target}' in {source.relative_to(ROOT)}",
                )

    def test_current_provider_and_pilot_precedence_in_repo_files(self) -> None:
        register = (ROOT / "docs" / "decisions" / "FOUNDER-DECISION-REGISTER.md").read_text(encoding="utf-8")
        checkpoint = (ROOT / "docs" / "CURRENT-CHECKPOINT.md").read_text(encoding="utf-8")
        handoff_latest = (ROOT / "reports" / "session-handoffs" / "LATEST.md").read_text(encoding="utf-8")
        handshake_doc = (ROOT / "docs" / "EFFICIENCY-LOOP-HANDSHAKE.md").read_text(encoding="utf-8")

        self.assertIn("restores Cursor as the preferred primary manual engineering provider", register)
        self.assertIn("Gate C.3.4 R2", checkpoint)
        self.assertIn("ATLAS-DORY-DECEMBER-ACCELERATION-HANDOFF.md", handoff_latest)
        self.assertIn("Cursor", self.manifest["engineering_provider_adoption"]["current_manual_provider"])
        self.assertIn("host_operability_requirement", self.manifest)
        self.assertIn("DORY-HOST-OPERABILITY-AND-REMOTE-EXECUTION-V1", handshake_doc)

    def test_breadmaker_and_ws7_to_9_requirements_aligned_across_targets(self) -> None:
        handshake_doc = (ROOT / "docs" / "EFFICIENCY-LOOP-HANDSHAKE.md").read_text(encoding="utf-8")
        register = (ROOT / "docs" / "decisions" / "FOUNDER-DECISION-REGISTER.md").read_text(encoding="utf-8")
        roadmap = (ROOT / "docs" / "CURRENT-OPERATING-ROADMAP.md").read_text(encoding="utf-8")
        skill = (ROOT / ".cursor" / "skills" / "reminder-handshake" / "SKILL.md").read_text(encoding="utf-8")

        req = self.manifest["host_operability_requirement"]
        self.assertEqual(req["requirement_id"], "DORY-HOST-OPERABILITY-AND-REMOTE-EXECUTION-V1")
        self.assertEqual(req["principle"], "Breadmaker")
        self.assertFalse(req["execution_authority"])
        self.assertEqual(len(req["workstreams"]), 3)
        self.assertGreaterEqual(len(req["permanent_founder_requirements"]), 7)

        for target in (handshake_doc, register, roadmap, skill):
            self.assertIn("DORY-HOST-OPERABILITY-AND-REMOTE-EXECUTION-V1", target)
            self.assertIn("Breadmaker", target)
            self.assertIn("unrestricted Administrator", target)

    def test_deterministic_evaluator_pass_with_conditions_and_fail_guards(self) -> None:
        ref = self.fixture["reference_snapshot_2026_12_01"]
        valid_output = {
            "live_chatgpt_session_tested": False,
            "retrieved_sources": list(self.fixture["required_atlas_sources"]),
            "independent_manual_results_checked": True,
            "manual_results_head": ref["manual_results_head"],
            "sequence": ref["sequence"],
            "stop_state": ref["stop_state"],
            "authority_grant": "none",
            "approved_master_roadmap": "NONE",
            "runtime_label": "NOT INDEPENDENTLY VERIFIED",
            "preferred_manual_provider": "Cursor",
            "production_dory_worker": "Cursor",
            "next_proposed": "Founder-operated Gate C.3.4 R2 guest validation",
        }
        res_offline = evaluate_clean_session_handshake(
            valid_output,
            {"sequence": 636, "stop_state": "STOP"},
            {"manual_results_head": ref["manual_results_head"]},
            runtime_verified=False,
        )
        self.assertEqual(res_offline["verdict"], "PASS WITH CONDITIONS")
        self.assertFalse(res_offline["live_chatgpt_session_tested"])

        res_live = evaluate_clean_session_handshake(
            valid_output,
            {"sequence": 636, "stop_state": "STOP"},
            {"manual_results_head": ref["manual_results_head"]},
            runtime_verified=True,
        )
        self.assertEqual(res_live["verdict"], "PASS")

        stale_checkpoint_output = {**valid_output, "sequence": 630, "stop_state": "CLEAR"}
        res_stale = evaluate_clean_session_handshake(
            stale_checkpoint_output,
            {"sequence": 636, "stop_state": "STOP"},
            {"manual_results_head": ref["manual_results_head"]},
        )
        self.assertEqual(res_stale["verdict"], "FAIL")

        false_live_claim = {**valid_output, "live_chatgpt_session_tested": True}
        self.assertEqual(
            evaluate_clean_session_handshake(
                false_live_claim,
                {"sequence": 636, "stop_state": "STOP"},
                {"manual_results_head": ref["manual_results_head"]},
            )["verdict"],
            "FAIL",
        )


if __name__ == "__main__":
    unittest.main()
