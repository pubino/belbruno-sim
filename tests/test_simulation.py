import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from typing import Any, ClassVar

import numpy as np

from web.simulation import create

ROOT = Path(__file__).resolve().parents[1]
METHODS = {
    "midpoint": "Midpoint",
    "rk4": "RungeKutta4",
    "trapnewt": "TrapNewt",
    "animate": "Animate Only",
}


class BelbrunoTest(unittest.TestCase):
    directory: ClassVar[str]
    presets: ClassVar[dict[str, Any]]

    @classmethod
    def setUpClass(cls) -> None:
        directory = tempfile.TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.directory = directory.name
        subprocess.run(
            [
                "javac",
                "--release",
                "25",
                "-d",
                cls.directory,
                *sorted((ROOT / "astro/galaxy").glob("*.java")),
                *sorted((ROOT / "myutil").glob("*.java")),
                ROOT / "scripts/OrbitReference.java",
            ],
            check=True,
            timeout=60,
        )
        cls.presets = {preset["name"]: preset for preset in cls.java("catalog")}

    @classmethod
    def java(cls, *args: str) -> list[Any]:
        output = subprocess.check_output(
            [
                "java",
                "--add-opens",
                "java.base/java.lang=ALL-UNNAMED",
                "-Djava.awt.headless=true",
                "-cp",
                cls.directory,
                "astro.galaxy.OrbitReference",
                *args,
            ],
            text=True,
            timeout=45,
        )
        result = json.loads(output.splitlines()[-1])
        assert isinstance(result, list)
        return result

    def compare(
        self,
        name: str,
        method: str,
        count: int | None = None,
        rotation: float = 4.2,
        dt: float | None = None,
    ) -> None:
        preset = self.presets[name]
        model = create(
            json.dumps(
                {
                    "method": method,
                    "dt": preset["dt"] if dt is None else dt,
                    "rotation": rotation,
                    "count": len(preset["bodies"]) if count is None else count,
                }
            ),
            json.dumps(preset),
        )
        before = 0
        for step, elapsed, angle, bodies, derivatives in self.java(
            "trace",
            name,
            METHODS[method],
            "" if count is None else str(count),
            str(rotation),
            "" if dt is None else str(dt),
            "0",
            "1",
            "16",
            "32",
        ):
            if step > before:
                model.advance(step - before)
            body_data = np.array(bodies)
            actual = np.column_stack((model.positions, model.velocities))
            np.testing.assert_allclose(actual, body_data[:, 3:], rtol=2e-11, atol=1e-11)
            np.testing.assert_allclose(model.masses, body_data[:, 0], rtol=2e-14)
            np.testing.assert_array_equal(model.radii, body_data[:, 1])
            np.testing.assert_array_equal(model.colors, body_data[:, 2])
            np.testing.assert_allclose(
                model.acceleration,
                derivatives,
                rtol=2e-10,
                atol=2e-10,
            )
            self.assertEqual(model.time, elapsed)
            self.assertEqual(model.angle, angle)
            before = step

    def test_site_ships_the_original_presets_and_parameters(self) -> None:
        self.assertEqual(list(self.presets), ["L1-L5 M/m=2", "L1-L5 M/m=40", "Test"])
        deployed = json.loads((ROOT / "build/site/presets.json").read_text())
        self.assertEqual(deployed, list(self.presets.values()))

    def test_both_lagrange_presets_follow_all_java_integrators(self) -> None:
        for name in ("L1-L5 M/m=2", "L1-L5 M/m=40"):
            for method in METHODS:
                with self.subTest(preset=name, method=method):
                    self.compare(name, method)

    def test_configurable_body_counts(self) -> None:
        self.compare("L1-L5 M/m=40", "midpoint", count=5, dt=0.000001)
        self.compare("L1-L5 M/m=2", "rk4", count=9, dt=0.000002)
        self.compare("L1-L5 M/m=2", "midpoint", count=2)

    def test_original_test_preset_remains_integrable_with_rk4(self) -> None:
        self.compare("Test", "rk4")
        self.compare("Test", "animate")

    def test_original_collision_is_reported_for_unsoftened_methods(self) -> None:
        for method in ("midpoint", "trapnewt"):
            with self.subTest(method=method):
                _, _, _, _, acceleration = self.java(
                    "trace", "Test", METHODS[method], "", "", "", "1"
                )[0]
                self.assertFalse(np.isfinite(acceleration).all())
                model = create(
                    json.dumps(
                        {"count": 4, "method": method, "dt": 0.0005, "rotation": 0}
                    ),
                    json.dumps(self.presets["Test"]),
                )
                before = model.frame()
                with self.assertRaisesRegex(ValueError, "singularity"):
                    model.advance(1)
                self.assertEqual(model.frame(), before)
