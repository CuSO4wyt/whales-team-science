import csv
import json
from pathlib import Path
import sys
import shutil
import tempfile
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import cohort_evidence as cohort
from verify_research import reproduction_evidence


class EvidenceTests(unittest.TestCase):
    def test_reproduction_checks_fresh_sample_and_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            for name in ("sample-summary.csv", "sample-reference.json", "figure3a-comparison.csv", "report.pdf"):
                shutil.copyfile(Path("outputs")/name, dest/name)
            self.assertIn("2,157 of 24,858", reproduction_evidence(dest))
            ref = dest/"sample-reference.json"
            changed = json.loads(ref.read_text())
            changed["d_tail_cut"] = 0
            ref.write_text(json.dumps(changed))
            with self.assertRaisesRegex(ValueError, "disagrees"):
                reproduction_evidence(dest)

    def test_changed_answer_or_artifact_cannot_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = root / "papers.npz"
            np.savez(data, year=[2000,2000,2001,2001], team=[1,2,1,2], D=[.7,0,.5,.5])
            plan = dict(breaks=[2000,2001,2002], teams=[[1,1],[2,2]], percentile=90, reference="period")
            rows = cohort.calculate(data, **plan)
            self.assertEqual([r["at_or_above"] for r in rows], [1,0,1,1])
            answer = "\n".join(cohort.table_lines(rows))
            with self.assertRaises(FileNotFoundError):
                cohort.verify(root, data, answer)
            (root/"method.json").write_text(json.dumps(plan))
            def save():
                with (root/"cohorts.csv").open("w") as out:
                    writer = csv.DictWriter(out, fieldnames=rows[0])
                    writer.writeheader()
                    writer.writerows(rows)
            save()
            self.assertIn("4 cohort rows", cohort.verify(root, data, answer))
            with self.assertRaisesRegex(ValueError, "answer"):
                cohort.verify(root, data, answer.replace("100.00%", "90.00%", 1))
            rows[0]["at_or_above"] = 0
            save()
            with self.assertRaisesRegex(ValueError, "disagrees"):
                cohort.verify(root, data, answer)
