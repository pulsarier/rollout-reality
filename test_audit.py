import json
import subprocess
import sys
import unittest
from pathlib import Path
from scripts.audit import audit

root = Path(__file__).resolve().parent


def sample(name):
    return json.loads((root / "examples" / (name + ".json")).read_text())


class ReleaseTests(unittest.TestCase):
    def test_cli(self):
        for name, verdict in dict(partial="contradicted", complete="consistent_in_sample",
                                  disabled="contradicted", unknown="inconclusive",
                                  platform="contradicted").items():
            with self.subTest(name=name):
                proc = subprocess.run([sys.executable, root / "scripts/audit.py",
                                       root / "examples" / (name + ".json")], capture_output=True)
                self.assertEqual(proc.returncode, int(name != "complete"), proc.stderr)
                self.assertEqual(json.loads(proc.stdout)["verdict"], verdict)

    def test_partial(self):
        result = audit(sample("partial"))
        self.assertEqual(result["in_scope"], 6)
        self.assertEqual(result["enabled"], ["A"])
        self.assertEqual(result["outside"], ["F"])
        self.assertEqual(result["unknown"][0]["id"], "G")
        self.assertEqual([r["reasons"] for r in result["excluded"]],
                         [["bucket"], ["plan"], ["region"], ["minimum"]])

    def test_full(self):
        self.assertEqual(audit(sample("complete"))["enabled"], ["A","B","G"])

    def test_off(self):
        self.assertEqual(len(audit(sample("disabled"))["excluded"]), 6)

    def test_zero(self):
        row = sample("partial")
        row["flag"]["percent"] = 0
        self.assertEqual(len(audit(row)["excluded"]), 6)

    def test_unknown(self):
        report = audit(sample("unknown"))
        self.assertEqual(report["unclassified"][0]["id"], "H")
        self.assertEqual(report["unknown"][0]["id"], "G")

    def test_empty(self):
        self.assertEqual(audit(dict(sample("complete"), accounts=[]))["verdict"], "inconclusive")

    def test_duplicate(self):
        row = sample("complete")
        row["accounts"] *= 2
        with self.assertRaises(ValueError):
            audit(row)

    def test_invalid(self):
        for change in ({"percent":101}, {"enabled":"false"}, {"override":True},
                       {"requires":{"minimum":"4.2-beta"}}):
            row = sample("partial")
            row["flag"].update(change)
            with self.assertRaises(ValueError):
                audit(row)

    def test_narrow_claim(self):
        row = sample("partial")
        row["claim"] = "Search is enabled for sampled US Pro users on 4.2.0+ in bucket 9."
        row["audience"] = row["flag"]["requires"]
        row["accounts"] = [r for r in row["accounts"] if r["bucket"] == 9]
        self.assertEqual(audit(row)["verdict"], "consistent_in_sample")
