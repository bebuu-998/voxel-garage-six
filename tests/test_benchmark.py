"""Independent checks of the published agent counts, models and timing data."""
import csv
import hashlib
import json
from pathlib import Path
import statistics
import tempfile
import unittest

from check import EXT, ROOT, wrap
from control import body
from fresh_run import create
import tiktoken


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


class GarageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads((ROOT / "public/data.json").read_bytes())
        cls.raw = json.loads((ROOT / "timing.json").read_bytes())
        cls.builds = {r["id"]: r for r in cls.doc["builds"]}

    def test_prompts_and_source(self):
        self.assertEqual(list(self.builds), ["rattle","rust","blood","zig","cpp","go"])
        brief = (ROOT / "brief.txt").read_bytes()
        self.assertEqual(brief.decode(),self.doc["brief"])
        for k, ext in EXT.items():
            with self.subTest(language=k):
                path = ROOT / k
                self.assertTrue((path / "GUIDE.txt").read_bytes().startswith(brief))
                code = (path / ("car."+ext)).read_text(encoding="utf-8-sig")
                full = path / ("main."+ext)
                self.assertEqual(wrap(k,code), full.read_text(encoding="utf8"))
                self.assertEqual(wrap(k,body(k)), (ROOT / "control" / ("main."+ext)).read_text(encoding="utf8"))
                events = [json.loads(x) for x in (path / "checks.jsonl").read_bytes().splitlines()]
                self.assertEqual(events[-1]["status"],0)
                self.assertEqual(events[-1]["sha256"],digest(full))
                self.assertEqual(events[-1]["grid"],digest(path / "grid.bin"))
                self.assertEqual(events[-1]["occupied"],self.builds[k]["voxels"])
                self.assertLessEqual(sum(e["status"] == 0 for e in events),3)
                self.assertLessEqual(sum(e["status"] != 0 for e in events),2)

    def test_empty_trial(self):
        with tempfile.TemporaryDirectory() as tmp:
            fresh=create(tmp)
            for lang,ext in EXT.items():
                self.assertEqual((fresh/lang/("car."+ext)).stat().st_size,0)
                self.assertEqual(digest(fresh/lang/"GUIDE.txt"),digest(ROOT/lang/"GUIDE.txt"))
                self.assertFalse((fresh/lang/"grid.bin").exists())

    def test_token_counts(self):
        tok=tiktoken.get_encoding("o200k_base")
        for k, ext in EXT.items():
            with self.subTest(language=k):
                b=self.builds[k]
                p=ROOT/k
                saved=json.loads((p/"usage.json").read_bytes())
                self.assertEqual(saved["status"],"task_complete")
                self.assertEqual((saved["model"],saved["effort"]),(b["model"],b["effort"]))
                counters=saved["history"][-1]
                self.assertEqual(counters["input_tokens"]+counters["output_tokens"],counters["total_tokens"])
                for key,value in counters.items():
                    self.assertEqual(b[key],value)
                for metric,name in [("code_tokens","car."+ext),("guide_tokens","GUIDE.txt"),("executable_tokens","main."+ext)]:
                    text=(p/name).read_text(encoding="utf-8-sig")
                    self.assertEqual(len(tok.encode_ordinary(text.strip())),b[metric])
                lines=(p/("car."+ext)).read_text(encoding="utf-8-sig").splitlines()
                self.assertEqual(sum(1 for line in lines if line.strip() and not line.lstrip().startswith("//")), b["lines"])

    def test_csv(self):
        self.assertEqual(digest(ROOT/"measurements.csv"),digest(ROOT/"public/measurements.csv"))
        with (ROOT/"measurements.csv").open(encoding="utf8",newline="") as f:
            results=list(csv.DictReader(f))
        self.assertEqual([r["id"] for r in results],list(EXT))
        for row in results:
            for key,value in self.builds[row["id"]].items():
                self.assertEqual(row[key],str(value))

    def test_timing_integrity(self):
        runs=self.raw["runs"]
        self.assertEqual(len(runs),504)
        ref=digest(ROOT/"control/grid.bin")
        self.assertEqual(ref,self.doc["control_sha256"])
        for t in ("creative","control"):
            for i in range(-5,37):
                block=[r for r in runs if r["test"]==t and r["round"]==i]
                self.assertCountEqual([r["language"] for r in block],list(EXT))
                self.assertCountEqual([r["position"] for r in block],range(1,7))
            for k,b in self.builds.items():
                with self.subTest(workload=t,language=k):
                    all_rows=[r for r in runs if r["test"]==t and r["language"]==k]
                    self.assertEqual(len(all_rows),42)
                    expected=ref if t=="control" else digest(ROOT/k/"grid.bin")
                    self.assertEqual({r["hash"] for r in all_rows},{expected})
                    self.assertTrue(all(r["ns"]>0 for r in all_rows))
                    rows=[r for r in all_rows if r["round"]>0]
                    self.assertCountEqual([r["position"] for r in rows],list(range(1,7))*6)
                    times=[r["ns"]/1e6 for r in rows]
                    q1, _, q3=statistics.quantiles(times,method="inclusive")
                    for key,number in [("q1",q1),("ms",statistics.median(times)),("q3",q3)]:
                        self.assertAlmostEqual(b[t+"_"+key],number,delta=0.00000051)


if __name__ == "__main__":
    unittest.main()

