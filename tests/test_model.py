import json
import unittest
from pathlib import Path

from kicad_agent.model import CircuitSpec


class CircuitSpecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        example = Path(__file__).parents[1] / "examples" / "led_resistor.json"
        cls.spec = CircuitSpec.from_dict(json.loads(example.read_text()))

    def test_example_validates(self):
        self.assertEqual(len(self.spec.components), 3)
        self.assertEqual(len(self.spec.nets), 3)

    def test_unconnected_pin_is_rejected(self):
        raw = self.spec.to_manifest()
        raw["nets"][-1]["connections"].pop()
        with self.assertRaisesRegex(ValueError, "unconnected pins"):
            CircuitSpec.from_dict(raw)


if __name__ == "__main__":
    unittest.main()
