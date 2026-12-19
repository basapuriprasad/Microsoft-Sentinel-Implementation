import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("triage", Path(__file__).resolve().parents[1] / "scripts" / "triage-offline.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TriageTests(unittest.TestCase):
    def base(self):
        return dict.fromkeys(module.STAGES, "pass")

    def test_transport_failure(self):
        case = self.base()
        case["transport"] = "fail"
        self.assertEqual(module.triage(case)["stage"], "transport")

    def test_unknown_before_failure(self):
        case = self.base()
        case["source"] = "unknown"
        case["processing"] = "fail"
        self.assertEqual(module.triage(case)["stage"], "source")

    def test_all_observed_pass(self):
        self.assertEqual(module.triage(self.base())["state"], "observed-pass")

    def test_invalid_state(self):
        case = self.base()
        case["source"] = "healthy"
        with self.assertRaises(ValueError):
            module.triage(case)

    def test_missing_stage(self):
        with self.assertRaises(ValueError):
            module.triage({"source": "pass"})


if __name__ == "__main__":
    unittest.main()
