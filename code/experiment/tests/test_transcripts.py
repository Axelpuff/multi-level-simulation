import asyncio
import tempfile
import unittest
from pathlib import Path

from experiment.analyze import analyze_model
from experiment.client import Caller
from experiment.fake import FakeClient
from experiment.run import run_condition, run_probes
from experiment.transcripts import CATEGORIES, build


class TestTranscriptsAndAnalysis(unittest.TestCase):
    def test_end_to_end_on_fake_data(self):
        root = Path(tempfile.mkdtemp())
        mdir = root / "fake__model"
        caller = Caller(FakeClient(seed=3), "fake/model", mdir, budget_usd=100.0)

        async def go():
            for cond in ("PD-0.2", "PD-0.8", "PD-CTRL", "RPS-0.8"):
                await run_condition(caller, "fake/model", cond, 20, True, mdir, "t")
            await run_probes(caller, "fake/model", mdir, "t", replicates=3)

        asyncio.run(go())
        out = root / "transcripts.md"
        build(root, out)
        text = out.read_text()
        for cat in CATEGORIES:
            self.assertIn(f"## {cat.title}", text)
        self.assertIn("Same prompt, every model", text)
        # the fake always defects at the known top, so that category must find nothing
        top = text.split("## Cooperates at the known top level")[1].split("## ")[0]
        self.assertIn("| fake/model | 0 |", top)

        res = analyze_model(mdir, root / "results")
        self.assertEqual(res["pd"]["PD-CTRL"]["by_level"]["2"]["est"], 0.0)
        self.assertTrue((root / "results" / "summary.md").exists())


if __name__ == "__main__":
    unittest.main()
