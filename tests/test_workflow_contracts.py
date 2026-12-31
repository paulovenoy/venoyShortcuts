import importlib.util
import json
import plistlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("shortcut_builder", ROOT / "tools/build.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)

class WorkflowContractTests(unittest.TestCase):
    def test_compiled_workflows(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(builder, "OUT", Path(temporary)):
            for path in sorted((ROOT / "tests/workflows").glob("*.json")):
                with self.subTest(shortcut=path.stem):
                    expected = json.loads(path.read_text(encoding="utf-8"))
                    builder.build(path.stem)
                    workflow = plistlib.loads((Path(temporary) / (path.stem + ".shortcut")).read_bytes())
                    self.assertEqual(path.stem, workflow["WFWorkflowName"])
                    self.assertEqual(expected["inputs"], workflow["WFWorkflowInputContentItemClasses"])
                    for check in expected["actions"]:
                        matches = [a["WFWorkflowActionParameters"] for a in workflow["WFWorkflowActions"]
                                   if a["WFWorkflowActionIdentifier"] == "is.workflow.actions." + check["id"]]
                        self.assertTrue(matches, check["id"])
                        for key, values in check.get("parameters", {}).items():
                            self.assertEqual([p.get(key) for p in matches], values, key)
