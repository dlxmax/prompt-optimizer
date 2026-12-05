import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "skills/gemini-call-design/scripts"))
import moves

RUBRIC = "Good: names the old idea and gives some evidence. Fair: not clearly named, or the evidence is weak."
ORDER = ["Excellent", "Good", "Fair", "Poor"]
OLD = {"a": {"D": "Fair"}, "b": {"D": "Good"}}
NEW = {"a": {"D": "Good"}, "b": {"D": "Good"}}


class Moves(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "a.txt").write_text("Well, maybe it's not entirely true, I think.")

    def row(self, **kw):
        base = moves.new_row(("a", "D"), ("Fair", "Good"), {"a": {"D": {"level": "Fair", "set_by": "owner"}}})
        return {**base, "rubric_old": "not clearly named", "rubric_new": "names the old idea",
                "quotes": ["maybe it's not entirely true"], "verdict": "right", "reason": "r", **kw}

    def check(self, rows, old=OLD, new=NEW):
        report, ok = moves.check(old, new, rows, RUBRIC, self.dir, ORDER)
        return "\n".join(report), ok

    def test_filled_row_passes_and_shows_away(self):
        text, ok = self.check([self.row()])
        self.assertTrue(ok)
        self.assertIn("AWAY Fair (set by owner)", text)
        self.assertIn("owner-set level: 0 of 1", text)

    def test_unread_rows_fail(self):
        for bad in ({"quotes": []}, {"quotes": ["the detonation was only softened"]}, {"quotes": ["maybe"]},
                    {"rubric_new": "softened but strong"}, {"rubric_old": ""}, {"verdict": "explained"},
                    {"reason": " "}, {"new": "Excellent"}):
            with self.subTest(bad):
                text, ok = self.check([self.row(**bad)])
                self.assertFalse(ok)
                self.assertIn("1 not read", text)

    def test_deleted_row_is_not_read(self):
        self.assertFalse(self.check([])[1])

    def test_wrong_verdict_fails(self):
        self.assertFalse(self.check([self.row(verdict="wrong")])[1])

    def test_only_owner_levels_count_as_agreement(self):
        for setter in ("me", "pipeline", "unknown"):
            text, _ = self.check([self.row(ref_level="Good", ref_set_by=setter)])
            self.assertIn("owner-set level: 0 of 0", text)

    def test_case_in_one_run_fails(self):
        text, ok = self.check([self.row()], new={"a": {"D": "Good"}})
        self.assertFalse(ok)
        self.assertIn("Not compared (in one run only): b/D", text)

    def test_init_never_overwrites(self):
        for name, data in (("o", OLD), ("n", NEW)):
            (self.dir / name).write_text(json.dumps(data))
        args = ["init", str(self.dir / "o"), str(self.dir / "n"), "-o", str(self.dir / "rows")]
        self.assertEqual(moves.main(args), 0)
        self.assertEqual(len(json.loads((self.dir / "rows").read_text())), 1)
        self.assertEqual(moves.main(args), 2)

    def test_merge_keeps_matching_filled_rows(self):
        for name, data in (("o", {**OLD, "c": {"D": "Poor"}}), ("n", {**NEW, "c": {"D": "Fair"}})):
            (self.dir / name).write_text(json.dumps(data))
        rows = self.dir / "rows"
        stale = {**self.row(case="c", old="Poor", new="Good"), "criterion": "D"}
        rows.write_text(json.dumps([self.row(), stale]))
        args = ["init", str(self.dir / "o"), str(self.dir / "n"), "-o", str(rows), "--merge"]
        self.assertEqual(moves.main(args), 0)
        out = {r["case"]: r for r in json.loads(rows.read_text())}
        self.assertEqual(out["a"]["verdict"], "right")
        self.assertEqual(out["c"]["verdict"], "")
        self.assertEqual((out["c"]["old"], out["c"]["new"]), ("Poor", "Fair"))


if __name__ == "__main__":
    unittest.main()
