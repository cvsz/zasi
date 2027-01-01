import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DependencySecurityFloorTests(unittest.TestCase):
    def test_reviewed_same_major_security_floors(self):
        manifest = json.loads((ROOT / "package.json").read_text())
        lock = json.loads((ROOT / "package-lock.json").read_text())["packages"]
        for name, floor in {"electron": (44, 9, 1), "vite": (8, 3, 7), "cross-spawn": (7, 1, 1), "fast-uri": (3, 1, 9)}.items():
            with self.subTest(name=name):
                matches = [v["version"] for p, v in lock.items() if p.endswith("/node_modules/" + name) or p == "node_modules/" + name]
                self.assertTrue(matches)
                for version in matches:
                    self.assertGreaterEqual(tuple(map(int, version.split("."))), floor)
        self.assertEqual(manifest["devDependencies"]["vite"], lock["node_modules/vite"]["version"])

    def test_compatible_yaml_and_semver_floors(self):
        manifest = json.loads((ROOT / "package.json").read_text())
        packages = json.loads((ROOT / "package-lock.json").read_text())["packages"]
        expected = {
            "node_modules/js-yaml": (4, 3, 3),
            "node_modules/semver": (7, 8, 6),
            "node_modules/app-builder-lib/node_modules/@electron/get/node_modules/semver": (6, 3, 2),
            "node_modules/tiny-async-pool/node_modules/semver": (5, 7, 3),
        }
        for name, floor in expected.items():
            with self.subTest(name=name):
                self.assertGreaterEqual(tuple(map(int, packages[name]["version"].split("."))), floor)
        self.assertEqual(manifest["devDependencies"]["semver"], packages["node_modules/semver"]["version"])
