import json
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import host_awareness as hosts


def config(**probe):
    return {"schema": hosts.SCHEMA, "peers": [{
        "name": "peer-1", "reachability": {"method": "tcp", "address": "127.0.0.1", "port": 12345, **probe},
        "capabilities": ["compute"],
    }]}


class HostAwarenessTests(unittest.TestCase):
    def test_optional_config_and_json_config(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "hosts.json"
            self.assertEqual({"schema": hosts.SCHEMA}, hosts.load_config(path, optional=True))
            with self.assertRaises(FileNotFoundError):
                hosts.load_config(path)
            path.write_text(json.dumps(config()), encoding="utf-8")
            self.assertEqual(config(), hosts.load_config(path))

    def test_local_observations_and_offline_peers(self):
        data = config()
        data["local_probes"] = {"hostname": True, "os": True, "gpu": True,
                                 "vpn_interfaces": ["tunnel-1", "tunnel-2"]}
        with (patch.object(hosts.socket, "gethostname", return_value="node-1"),
              patch.object(hosts.platform, "system", return_value="System"),
              patch.object(hosts, "detect_gpu", return_value=True),
              patch.object(hosts, "interface_names", return_value={"tunnel-2"}),
              patch.object(hosts, "peer_reachable") as peer_probe):
            report = hosts.observe(data, no_network=True)
        peer_probe.assert_not_called()
        self.assertEqual({"hostname": "node-1", "os": "System", "gpu": True,
                          "vpn_interfaces": {"tunnel-1": False, "tunnel-2": True}}, report["local"])
        self.assertEqual({"name": "peer-1", "status": "SKIPPED", "reachable": None,
                          "capabilities": ["compute"]}, report["peers"][0])

    def test_default_tcp_timeout_and_failed_tcp(self):
        with patch.object(socket, "create_connection") as connect:
            self.assertTrue(hosts.observe(config())["peers"][0]["reachable"])
            connect.assert_called_once_with(("127.0.0.1", 12345), timeout=1)
            connect.side_effect = OSError("Unavailable")
            self.assertEqual("UNREACHABLE", hosts.observe(config())["peers"][0]["status"])

    def test_icmp_unavailable(self):
        with patch.object(hosts.shutil, "which", return_value=None):
            self.assertEqual("UNKNOWN", hosts.observe(config(method="icmp"))["peers"][0]["status"])

    def test_schema_bounds_and_unknown_fields(self):
        for data in (config(port=True), config(port=0), config(port=None), config(timeout_ms=99),
                     config(timeout_ms=10001), config(address="-n"), config(command="invalid"),
                     config(method="command"), {**config(), "local_probes": {"vpn_interfaces": ["vpn", "vpn"]}},
                     {**config(), "peers": config()["peers"] * 2}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                hosts.validate_config(data)
        hosts.validate_config(config(timeout_ms=10000, port=65535))
