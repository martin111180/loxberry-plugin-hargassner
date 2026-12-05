"""Test: Momentaufnahme des Datensatzes im Log, wenn sich das Topic "stoerung" ändert.

Braucht paho-mqtt und pyserial (die Bridge importiert sie); in der CI installiert.
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plugin", "bin"))

import hargassner_bridge  # noqa: E402
from hargassner_bridge import DEFAULT_CONFIG, Bridge  # noqa: E402

BASE = ["pm"] + ["0"] * 81 + ["928", "9", "cf1", "5", "ffff", "0", "0", "tm", "2026-12-05", "07:00:00"]


def frame(**changes):
    values = list(BASE)
    for key, value in changes.items():
        values[int(key[1:])] = value
    return values


class SnapshotTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        cfg = dict(DEFAULT_CONFIG)
        cfg["fields"] = {"82": {"name": "", "type": "hex", "bits": {"11": "Störung"}}}
        self.bridge = Bridge(cfg, os.path.join(self.tmp.name, "status.json"))
        self.bridge.mqtt.publish = mock.Mock()
        # Länge festlegen (drei gleich lange Datensätze ohne Störung: 0x028)
        for _ in range(3):
            self.bridge.handle_frame(frame(i82="28"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_snapshot_without_change(self):
        with self.assertNoLogs("hargassner_bridge", level="WARNING"):
            self.bridge.handle_frame(frame(i82="28"))

    def test_snapshot_on_change_and_followup(self):
        with self.assertLogs("hargassner_bridge", level="WARNING") as logs:
            self.bridge.handle_frame(frame(i82="928", i19="42"))
        text = "\n".join(logs.output)
        self.assertIn("stoerung wechselt von 0 auf 1", text)
        self.assertIn("82=928", text)
        self.assertIn("19: 0 → 42", text)
        self.assertIn("82: 28 → 928", text)

        # 60 s später: zweite Aufnahme mit Unterschieden zum Datensatz beim Wechsel
        later = hargassner_bridge.time.time() + hargassner_bridge.SNAPSHOT_FOLLOWUP_SECONDS + 1
        with mock.patch.object(hargassner_bridge.time, "time", return_value=later):
            with self.assertLogs("hargassner_bridge", level="WARNING") as logs:
                self.bridge.handle_frame(frame(i82="928", i19="42", i30="7"))
        text = "\n".join(logs.output)
        self.assertIn("60 s nach dem Wechsel", text)
        self.assertIn("30: 0 → 7", text)
        self.assertNotIn("19: 0 → 42", text)


if __name__ == "__main__":
    unittest.main()
