"""Host tests for Invoke-DoryC34HostPreflight.ps1 (synthetic fixtures + live host)."""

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
        "privilege_context": {"user": "TEST\\Fixture", "is_admin": True},
        "vms": [
            {"name": "DORY-Pilot-Staging", "id": "11fa58ec-d3e2-4f35-b450-33cab4e990ac", "state": "Off", "generation": 2},
            {"name": "DORY-Pilot-Gateway", "id": "9a6e591c-73ed-4e47-be52-763723eafae4", "state": "Off", "generation": 2},
            {"name": "DORY-Pilot-Worker", "id": "b427c316-ba98-4a38-93aa-2aed713f8983", "state": "Off", "generation": 2},
            {"name": "DORY-Recovery-Test", "id": "fc9d6546-2baf-4d00-9f11-d4520a86c41d", "state": "Off", "generation": 2},
        ],
        "vms_error": None,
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
    def test_synthetic_pass(self) -> None:
        code, data = run_preflight(base_passing_fixture())
        self.assertEqual(code, 0)
        self.assertEqual(data["verdict"], "PASS")
        self.assertEqual(data["authority_grant"], "none")
        self.assertEqual(len(data["checks"]), 9)
        self.assertTrue(all(c["status"] == "PASS" for c in data["checks"]))

    def test_synthetic_fail_on_running_vm_seagate_dvd_and_clear_stop(self) -> None:
        fx = base_passing_fixture()
        fx["vms"][1]["state"] = "Running"
        fx["gateway_dvd"][0]["path"] = "C:\\evil.iso"
        fx["control"]["published_stop"] = "CLEAR"
        fx["disks"].append({"number": 1, "friendly_name": "Seagate Backup Plus", "bus_type": "USB", "operational_status": "Online", "size_bytes": 4000000000000})
        code, data = run_preflight(fx)
        self.assertEqual(code, 1)
        self.assertEqual(data["verdict"], "FAIL")
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["vm_power_states"]["status"], "FAIL")
        self.assertEqual(by_id["gateway_dvd"]["status"], "FAIL")
        self.assertEqual(by_id["dory_stop_state"]["status"], "FAIL")
        self.assertEqual(by_id["seagate_disconnected"]["status"], "FAIL")

    def test_synthetic_unknown_on_hyperv_privilege_error(self) -> None:
        fx = base_passing_fixture()
        fx["vms"] = None
        fx["vms_error"] = "You do not have the required permission to complete this task."
        code, data = run_preflight(fx)
        self.assertEqual(code, 2)
        self.assertEqual(data["verdict"], "UNKNOWN")
        by_id = {c["id"]: c for c in data["checks"]}
        self.assertEqual(by_id["vm_power_states"]["status"], "UNKNOWN")
        self.assertEqual(by_id["gateway_guid"]["status"], "UNKNOWN")
        self.assertIn("permission", by_id["vm_power_states"]["error_detail"])

    def test_live_host_preflight_passes_cleanly(self) -> None:
        code, data = run_preflight(None)
        self.assertEqual(code, 0, msg=f"Live host preflight returned {code}: {json.dumps(data, indent=2)}")
        self.assertEqual(data["verdict"], "PASS")
        self.assertEqual(data["mode"], "LIVE")
        self.assertEqual(len(data["checks"]), 9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
