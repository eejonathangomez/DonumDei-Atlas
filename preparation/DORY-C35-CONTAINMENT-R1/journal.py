"""Current-boot containment journal for Gate C.3.5 preparation.

Host-side logic only. This module does not import the R2 payload and does not
call nft, ip, sysctl, systemctl, or any guest command. It is not authorized
for installation or live application.
"""

APPLY_ORDER = (
    "same_boot_preflight",
    "manifest_pin",
    "baseline_link_down",
    "reserve_journal",
    "snapshot",
    "firewall",
    "verify_expected_policy",
    "record_firewall_applied",
    "rename_address_and_link_up",
    "recheck_identity_and_routes",
)

ROLLBACK_ORDER = (
    "link_down",
    "compare_live_policy",
    "remove_owned_address_and_restore_name",
    "delete_firewall_only_when_permitted",
)

VOLATILE_EVIDENCE = (
    "journal.json",
    "before.nft",
    "before-addresses",
    "before-routes4",
    "before-routes6",
    "squid.conf",
)

_HEX = set("0123456789abcdef")
_FIREWALL_MAY_EXIST = {
    "firewall_applied",
    "link_up",
    "accepted",
    "stopped",
    "rollback_link_down",
}


class Refuse(RuntimeError):
    """Fail closed. A refusal is not a rollback and does not delete a firewall."""


def require_same_boot(preflight_exit, preflight_boot, current_boot):
    if preflight_exit != 0:
        raise Refuse("same-boot preflight exit must be 0")
    if not isinstance(current_boot, str) or not current_boot:
        raise Refuse("current boot id missing")
    if not isinstance(preflight_boot, str) or preflight_boot != current_boot:
        raise Refuse("preflight boot id is not the current boot")


def begin(preflight_exit, preflight_boot, current_boot, manifest_pin, existing_phase):
    require_same_boot(preflight_exit, preflight_boot, current_boot)
    if not isinstance(manifest_pin, str) or len(manifest_pin) != 64 or set(manifest_pin) - _HEX:
        raise Refuse("manifest pin must be 64 lowercase hex characters")
    if existing_phase is not None:
        raise Refuse("an existing journal blocks another apply")
    return {
        "phase": "reserved",
        "boot": current_boot,
        "manifest_pin": manifest_pin,
        "policy_verified": False,
        "policy_unchanged": None,
        "link_down_confirmed": False,
    }


def note_snapshot(journal):
    _expect(journal, "reserved")
    return _copy(journal, phase="snapshotted")


def note_firewall_applied(journal, policy_matches_expected):
    _expect(journal, "snapshotted")
    if policy_matches_expected is not True:
        raise Refuse("live firewall does not match the expected policy")
    return _copy(journal, phase="firewall_applied", policy_verified=True)


def note_link_up(journal):
    _expect(journal, "firewall_applied")
    if journal.get("policy_verified") is not True:
        raise Refuse("link up requires a verified firewall")
    return _copy(journal, phase="link_up", link_down_confirmed=False)


def note_accepted(journal, observations_pass):
    _expect(journal, "link_up")
    if observations_pass is not True:
        raise Refuse("acceptance observations failed")
    return _copy(journal, phase="accepted")


def interrupt(journal):
    phase = journal.get("phase")
    if phase in {"reserved", "snapshotted"}:
        return _copy(journal, phase="stopped", policy_verified=False)
    if phase in {"firewall_applied", "link_up", "accepted"}:
        return _copy(journal, phase="stopped")
    raise Refuse("interrupt does not apply after rollback has started")


def confirm_link_down(journal, link_is_down):
    if journal.get("phase") not in _FIREWALL_MAY_EXIST:
        raise Refuse("link-down confirmation is only for a journal that may have a firewall")
    if link_is_down is not True:
        raise Refuse("link is not down")
    return _copy(journal, phase="rollback_link_down", link_down_confirmed=True)


def note_policy_comparison(journal, policy_unchanged):
    _expect(journal, "rollback_link_down")
    if journal.get("link_down_confirmed") is not True:
        raise Refuse("compare the live policy only after link-down is confirmed")
    updated = _copy(journal, policy_unchanged=policy_unchanged is True)
    if policy_unchanged is not True:
        return _copy(updated, phase="firewall_retained")
    return updated


def deletion_permitted(journal):
    return bool(
        journal.get("phase") == "rollback_link_down"
        and journal.get("link_down_confirmed") is True
        and journal.get("policy_verified") is True
        and journal.get("policy_unchanged") is True
    )


def note_firewall_deleted(journal):
    if not deletion_permitted(journal):
        raise Refuse("firewall deletion is not permitted")
    return _copy(journal, phase="rollback_complete")


def recover(phase, live_firewall_present):
    """Choose a hard-kill action. An incomplete journal never authorizes deletion."""
    if phase in {None, "reserved", "snapshotted"}:
        if live_firewall_present:
            return "link_down_and_retain"
        return "abandon_without_delete"
    if phase in _FIREWALL_MAY_EXIST:
        return "link_down_then_delete_only_if_unchanged"
    if phase in {"firewall_retained", "rollback_complete"}:
        return "do_not_delete"
    raise Refuse("unknown journal phase")


def gate_passed(preflight_exit, preflight_boot, current_boot, observations_pass):
    require_same_boot(preflight_exit, preflight_boot, current_boot)
    if observations_pass is not True:
        raise Refuse("live acceptance failed")
    return True


def _expect(journal, phase):
    if journal.get("phase") != phase:
        raise Refuse(f"expected phase {phase}")


def _copy(journal, **changes):
    updated = dict(journal)
    updated.update(changes)
    return updated
