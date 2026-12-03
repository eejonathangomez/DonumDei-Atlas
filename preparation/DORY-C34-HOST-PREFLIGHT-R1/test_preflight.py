"""Host tests for Invoke-DoryC34HostPreflight.ps1 (WS1/WS3 scenarios + live host)."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "Invoke-DoryC34HostPreflight.ps1"


def base_passing_fixture() -> dict:
    return {
        "mode": "FIXTURE",
        "script_path": str(SCRIPT),
        "privilege_context": {"user": "TEST\\Fixture", "is_admin": True, "integrity_level": "High"},
        "vms": [
            {"name": "DORY-Pilot-Staging", "id": "11fa58ec-d3e2-4f35-b450-33cab4e990ac", "state": "Off", "generation": 2},
            {"name": "DORY-Pilot-Gateway", "id": "9a6e591c-73ed-4e47-be52-763723eafae4", "state": "Off", "generation": 2},
            {"name": "DORY-Pilot-Worker", "id": "b427c316-ba98-4a38-93aa-2aed713f8983", "state": "Off", "generation": 2},
            {"name": "DORY-Recovery-Test", "id": "fc9d6546-2baf-4d00-9f11-d4520a86c41d", "state": "Off", "generation": 2},
        ],
        "vms_error": None,
        "gateway_firmware": {
            "secure_boot": "On",
            "secure_boot_template": "MicrosoftUEFICertificateAuthority",
            "preferred_network_boot": "IPv4",
            "boot_order": [
                {
                    "boot_type": "File",
                    "description": "Ubuntu",
                    "firmware_path": "HD(1,GPT,260E985F-BCC6-4FA9-9E6D-66B07346B934,0x800,0x17D800)/\\EFI\\ubuntu\\shimx64.efi",
                },
                {
                    "boot_type": "Drive",
                    "description": "EFI SCSI Device",
                    "firmware_path": "AcpiEx(VMBus,0,0)/VenHw(9B17E5A2-0891-42DD-B653-80B5C22809BA,D96361BAA104294DB60572E2FFB1DC7F7BDC42DAD9B0F94FAA6ECF48694472DD)/Scsi(0,1)",
                },
                {
                    "boot_type": "Network",
                    "description": "EFI Network",
                    "firmware_path": "AcpiEx(VMBus,0,0)/VenHw(9B17E5A2-0891-42DD-B653-80B5C22809BA,635161F83EDFC546913FF2D2F965ED0E7E02307A5AFAD04692E0F0F60FC72D94)/MAC(000000000000)",
                },
                {
                    "boot_type": "Drive",
                    "description": "EFI SCSI Device",
                    "firmware_path": "AcpiEx(VMBus,0,0)/VenHw(9B17E5A2-0891-42DD-B653-80B5C22809BA,D96361BAA104294DB60572E2FFB1DC7F7BDC42DAD9B0F94FAA6ECF48694472DD)/Scsi(0,0)",
                },
            ],
        },
        "gateway_firmware_error": None,
        "switches": [
            {"name": "DORY-Pilot-Private", "switch_type": "Private"},
            {"name": "Default Switch", "switch_type": "Internal"},
        ],
        "switches_error": None,
        "vm_adapters": [
            {"vm_name": "DORY-Pilot-Staging", "name": "Network Adapter", "switch_name": "", "mac_address": "00155D013403"},
            {"vm_name": "DORY-Pilot-Gateway", "name": "Network Adapter", "switch_name": "DORY-Pilot-Private", "mac_address": "00155D013402"},
            {"vm_name": "DORY-Pilot-Worker", "name": "Network Adapter", "switch_name": "DORY-Pilot-Private", "mac_address": "00155D013401"},
        ],
        "vm_adapters_error": None,
        "host_adapters": [
            {"name": "Wi-Fi", "description": "Wireless", "status": "Up", "mac_address": "84C5A656624C"},
        ],
        "host_adapters_error": None,
        "gateway_dvd": [
            {"vm_name": "DORY-Pilot-Gateway", "controller_type": "SCSI", "controller_number": 0, "controller_location": 1, "path": ""},
        ],
        "gateway_dvd_error": None,
        "all_dvds": [
            {"vm_name": "DORY-Pilot-Staging", "controller_type": "SCSI", "controller_number": 0, "controller_location": 1, "path": ""},
            {"vm_name": "DORY-Pilot-Gateway", "controller_type": "SCSI", "controller_number": 0, "controller_location": 1, "path": ""},
            {"vm_name": "DORY-Pilot-Worker", "controller_type": "SCSI", "controller_number": 0, "controller_location": 1, "path": ""},
            {"vm_name": "DORY-Recovery-Test", "controller_type": "SCSI", "controller_number": 0, "controller_location": 1, "path": ""},
        ],
        "all_dvds_error": None,
        "vhdx": [
            {"vm_name": "DORY-Pilot-Staging", "controller_type": "SCSI", "controller_number": 0, "controller_location": 0, "path": "C:\\DORY-Pilot-Package-Staging-V1\\staging_87CCD353-FECB-4832-ABF2-FDB96F383E35.avhdx"},
            {"vm_name": "DORY-Pilot-Gateway", "controller_type": "SCSI", "controller_number": 0, "controller_location": 0, "path": "C:\\DORY-Pilot-Isolation-V1\\DORY-Pilot-Gateway.vhdx"},
            {"vm_name": "DORY-Pilot-Gateway", "controller_type": "SCSI", "controller_number": 0, "controller_location": 2, "path": "C:\\DORY-Pilot-Package-Staging-V1\\DORY-Pilot-Transfer-V1.vhdx"},
            {"vm_name": "DORY-Pilot-Worker", "controller_type": "SCSI", "controller_number": 0, "controller_location": 0, "path": "C:\\DORY-Pilot-Isolation-V1\\DORY-Pilot-Worker.vhdx"},
            {"vm_name": "DORY-Recovery-Test", "controller_type": "SCSI", "controller_number": 0, "controller_location": 0, "path": "C:\\ProgramData\\Microsoft\\Windows\\Virtual Hard Disks\\DORY-Recovery-System.vhdx"},
        ],
        "vhdx_error": None,
        "r2_iso": {
            "path": "C:\\Users\\eejon\\DonumDei-Atlas\\artifacts\\DORY-C3\\C34-R2\\DORY-C34-R2.iso",
            "size_bytes": 71680,
            "sha256": "CC0260EE04856AE73210559E4B971FA6A11F12D437914F7072B7951032DA2B0D",
        },
        "r2_iso_error": None,
        "control": {
            "local_stop": "STOP",
            "local_stop_error": None,
            "published_stop": "STOP",
            "published_stop_err": None,
            "remote_main_sha": "9f4d63025fd32d82eee08ac04fa438a26c0e5c73",
            "fetched_main_sha": "9f4d63025fd32d82eee08ac04fa438a26c0e5c73",
            "live_remote_verified": True,
            "ready_present": False,
            "sync_stop_present": False,
            "auto_ready_present": False,
        },
        "disks": [
            {"number": 0, "friendly_name": "INTEL SSDPEKNW020T8", "bus_type": "NVMe", "operational_status": "Online", "size_bytes": 2048408248320},
        ],
        "disks_error": None,
        "volumes": [
            {"drive_letter": "C", "label": "Windows", "drive_type": "Fixed", "size_bytes": 2046301708288},
        ],
        "volumes_error": None,
    }


def run_preflight(fixture: dict | None = None) -> tuple[int, dict]:
    args = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(SCRIPT)]
    if fixture is not None:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump(fixture, fh)
            tmp_path = Path(fh.name)
        try:
            res = subprocess.run([*args, "-FixtureJsonPath", str(tmp_path)], capture_output=True, text=True)
        finally:
            tmp_path.unlink(missing_ok=True)
    else:
        res = subprocess.run(args, capture_output=True, text=True)
    payload = json.loads(res.stdout)
    return res.returncode, payload


class PreflightTests(unittest.TestCase):
    def test_00_synthetic_baseline_pass(self) -> None:
        code, data = run_preflight(base_passing_fixture())
        self.assertEqual(code, 0)
        self.assertEqual(data["verdict"], "PASS")
        self.assertEqual(data["authority_grant"], "none")
        self.assertEqual(len(data["checks"]), 11)
        self.assertTrue(all(c["status"] == "PASS" for c in data["checks"]))

    def test_01_unauthorized_vm_identity_or_state(self) -> None:
        fx = base_passing_fixture()
        fx["vms"][1]["id"] = "00000000-0000-0000-0000-000000000000"
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["gateway_guid"]["status"], "FAIL")
        self.assertEqual(by_id["vm_power_states"]["status"], "FAIL")

    def test_02_unexpected_adapter_or_switch(self) -> None:
        fx = base_passing_fixture()
        fx["vm_adapters"].append(
            {"vm_name": "DORY-Pilot-Gateway", "name": "Rogue Adapter", "switch_name": "Default Switch", "mac_address": "00155D013499"}
        )
        fx["switches"].append({"name": "RogueSwitch", "switch_type": "Internal"})
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["network_adapters"]["status"], "FAIL")
        self.assertEqual(by_id["virtual_switches"]["status"], "FAIL")
        self.assertEqual(by_id["extra_infrastructure"]["status"], "FAIL")

    def test_03_external_network_attachment(self) -> None:
        fx = base_passing_fixture()
        fx["switches"].append({"name": "ExternalBridge", "switch_type": "External"})
        fx["vm_adapters"][1]["switch_name"] = "ExternalBridge"
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["virtual_switches"]["status"], "FAIL")
        self.assertEqual(by_id["network_adapters"]["status"], "FAIL")

    def test_04_incorrect_dvd_location_or_nonempty_dvd(self) -> None:
        fx = base_passing_fixture()
        fx["gateway_dvd"][0]["controller_location"] = 3
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        self.assertEqual({c["id"]: c for c in data["checks"]}["gateway_dvd"]["status"], "FAIL")

        fx2 = base_passing_fixture()
        fx2["all_dvds"][2]["path"] = "C:\\rogue.iso"
        code2, data2 = run_preflight(fx2)
        self.assertEqual(code2, 1)
        self.assertEqual({c["id"]: c for c in data2["checks"]}["gateway_dvd"]["status"], "FAIL")

    def test_05_unexpected_vhdx_attachment(self) -> None:
        fx = base_passing_fixture()
        fx["vhdx"].append(
            {"vm_name": "DORY-Pilot-Worker", "controller_type": "SCSI", "controller_number": 0, "controller_location": 2, "path": "C:\\rogue.vhdx"}
        )
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        self.assertEqual({c["id"]: c for c in data["checks"]}["vhdx_attachments"]["status"], "FAIL")

    def test_06_wrong_iso_fingerprint_or_size(self) -> None:
        fx = base_passing_fixture()
        fx["r2_iso"]["sha256"] = "A" * 64
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        self.assertEqual({c["id"]: c for c in data["checks"]}["r2_iso_integrity"]["status"], "FAIL")

    def test_07_missing_cleared_or_uncached_stop(self) -> None:
        fx = base_passing_fixture()
        fx["control"]["published_stop"] = "CLEAR"
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        self.assertEqual({c["id"]: c for c in data["checks"]}["dory_stop_state"]["status"], "FAIL")

        # Stale cached remote STOP without live ls-remote/fetch verification must fail-closed as UNKNOWN
        fx_stale = base_passing_fixture()
        fx_stale["control"]["live_remote_verified"] = False
        code_stale, data_stale = run_preflight(fx_stale)
        self.assertEqual(code_stale, 2)
        self.assertEqual({c["id"]: c for c in data_stale["checks"]}["dory_stop_state"]["status"], "UNKNOWN")

    def test_08_unknown_or_seagate_disk_attachment(self) -> None:
        fx = base_passing_fixture()
        fx["disks"].append({"number": 1, "friendly_name": "Seagate Backup Plus", "bus_type": "USB", "operational_status": "Online", "size_bytes": 4000000000000})
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["seagate_disconnected"]["status"], "FAIL")
        self.assertEqual(by_id["extra_infrastructure"]["status"], "FAIL")

        fx2 = base_passing_fixture()
        fx2["disks"].append({"number": 2, "friendly_name": "Unknown NVMe", "bus_type": "NVMe", "operational_status": "Online", "size_bytes": 512000000000})
        code2, data2 = run_preflight(fx2)
        self.assertEqual(code2, 1)
        self.assertEqual({c["id"]: c for c in data2["checks"]}["seagate_disconnected"]["status"], "FAIL")

    def test_09_denied_or_incomplete_host_queries_fail_closed_unknown(self) -> None:
        fx = base_passing_fixture()
        fx["vms"] = None
        fx["vms_error"] = "You do not have the required permission to complete this task."
        code, data = run_preflight(fx)
        self.assertEqual(code, 2)
        self.assertEqual(data["verdict"], "UNKNOWN")
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["vm_power_states"]["status"], "UNKNOWN")
        self.assertEqual(by_id["gateway_guid"]["status"], "UNKNOWN")
        self.assertEqual(by_id["extra_infrastructure"]["status"], "UNKNOWN")

    def test_10_unexpected_additional_infrastructure_extra_vm(self) -> None:
        fx = base_passing_fixture()
        fx["vms"].append({"name": "DORY-Rogue-VM", "id": "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee", "state": "Off", "generation": 2})
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["vm_power_states"]["status"], "FAIL")
        self.assertEqual(by_id["extra_infrastructure"]["status"], "FAIL")
        self.assertIn("DORY-Rogue-VM", by_id["extra_infrastructure"]["summary"])

    def test_11_gateway_efi_firmware_and_boot_order_enforced(self) -> None:
        fx = base_passing_fixture()
        fx["gateway_firmware"]["boot_order"][0]["description"] = "EFI DVD"
        fx["gateway_firmware"]["boot_order"][0]["boot_type"] = "Drive"
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        self.assertEqual({c["id"]: c for c in data["checks"]}["gateway_firmware"]["status"], "FAIL")

        fx2 = base_passing_fixture()
        fx2["gateway_firmware"] = None
        fx2["gateway_firmware_error"] = "Denied firmware query"
        code2, data2 = run_preflight(fx2)
        self.assertEqual(code2, 2)
        self.assertEqual({c["id"]: c for c in data2["checks"]}["gateway_firmware"]["status"], "UNKNOWN")

    def test_12_live_host_preflight_passes_cleanly(self) -> None:
        code, data = run_preflight(None)
        self.assertEqual(code, 0, msg=f"Live host preflight returned {code}: {json.dumps(data, indent=2)}")
        self.assertEqual(data["verdict"], "PASS")
        self.assertEqual(data["mode"], "LIVE")
        self.assertEqual(Path(data["script_path"]).resolve(), SCRIPT.resolve())
        self.assertEqual(len(data["checks"]), 11)
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertTrue(by_id["dory_stop_state"]["observed"]["live_remote_verified"])
        self.assertEqual(by_id["gateway_firmware"]["status"], "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
