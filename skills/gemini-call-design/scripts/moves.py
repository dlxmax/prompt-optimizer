#!/usr/bin/env python3
"""Evidence table for levels that moved between two grader runs.

  moves.py init  OLD NEW -o ROWS [--ref REF] [--merge]
  moves.py check OLD NEW ROWS --rubric FILE --sources DIR --levels Excellent,Good,Fair,Poor

OLD, NEW: {"case": {"criterion": "Level"}}
REF:      {"case": {"criterion": {"level": "Fair", "set_by": "owner|me|pipeline"}}}
Sources:  DIR/<case>.txt, the student's own text. --rubric: the owner's rubric text.

init writes one empty row per moved level. Fill each from the source text:
  rubric_old, rubric_new  the rubric's words for each level, copied
  quotes                  the student's words that decide it, copied (a list)
  verdict                 right | wrong (is NEW the right level? unclear: decide from the book behind the rubric)
  reason                  why those words meet one level and not the other
init refuses an existing ROWS file; --merge rewrites it instead, keeping each filled row whose
case, criterion, old and new level still match a move, and reports the rest as dropped.
check recomputes the moves, so a deleted row still counts as not read.
Exit 0 only when every move is read, none is wrong and every case was compared.
"""
import argparse
import json
import re
import sys
from pathlib import Path

VERDICTS = ("right", "wrong")
SETTERS = ("owner", "me", "pipeline")
MIN_QUOTE_WORDS = 4


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def norm(text):
    return " ".join(re.findall(r"\w+", text.lower()))


def contains(text, part):
    return bool(norm(part)) and f" {norm(part)} " in f" {norm(text)} "


def pairs(run):
    return {(case, crit): lvl for case, crits in run.items() for crit, lvl in crits.items()}


def compare(old, new):
    """Return (moved, not_compared): moved maps (case, criterion) to (old, new)."""
    a, b = pairs(old), pairs(new)
    moved = {k: (a[k], b[k]) for k in a if k in b and a[k] != b[k]}
    return moved, sorted(set(a) ^ set(b))


def new_row(key, levels, ref):
    case, crit = key
    r = ref.get(case, {}).get(crit, {})
    return {"case": case, "criterion": crit, "old": levels[0], "new": levels[1],
            "ref_level": r.get("level", ""), "ref_set_by": r.get("set_by", "unknown"),
            "rubric_old": "", "rubric_new": "", "quotes": [], "verdict": "", "reason": ""}


def faults(row, levels, rubric, sources):
    """What keeps this row from counting as read."""
    out = []
    if (row.get("old"), row.get("new")) != levels:
        out.append("row is from another run")
    for field in ("rubric_old", "rubric_new"):
        if not contains(rubric, row.get(field) or ""):
            out.append(f"{field} empty or not in the rubric")
    src = Path(sources) / f"{row['case']}.txt"
    quotes = row.get("quotes") or []
    if not src.is_file():
        out.append(f"no source text at {src}")
    elif not isinstance(quotes, list) or not quotes:
        out.append("no quotes")
    else:
        text = src.read_text(encoding="utf-8")
        out += [f"quote under {MIN_QUOTE_WORDS} words: {q!r}" for q in quotes
                if len(norm(q).split()) < MIN_QUOTE_WORDS]
        out += [f"quote not in the source: {q!r}" for q in quotes if not contains(text, q)]
    if row.get("verdict") not in VERDICTS:
        out.append("verdict is not " + "/".join(VERDICTS))
    if not (row.get("reason") or "").strip():
        out.append("no reason")
    return out


def direction(row, levels, order):
    """Did the move go toward or away from the reference level?"""
    ref = row.get("ref_level")
    if not ref:
        return "no reference"
    was, now = (abs(order.index(x) - order.index(ref)) for x in levels)
    return "AWAY" if now > was else "toward" if now < was else "same distance"


def check(old, new, rows, rubric, sources, order):
    """Return (report lines, ok)."""
    moved, missing = compare(old, new)
    used = {l for pair in moved.values() for l in pair} | {r["ref_level"] for r in rows if r.get("ref_level")}
    if used - set(order):
        raise ValueError(f"levels not in --levels: {sorted(used - set(order))}")
    by_key = {(r["case"], r["criterion"]): r for r in rows}
    lines, read = [], []
    for key, levels in sorted(moved.items()):
        row = by_key.get(key)
        bad = faults(row, levels, rubric, sources) if row else ["no row"]
        way = direction(row, levels, order) if row else "no reference"
        setter = row.get("ref_set_by") if row else None
        setter = setter if setter in SETTERS else "unknown"
        ref = f"{way} {row['ref_level']} (set by {setter})" if row and row.get("ref_level") else way
        state = f"NOT READ: {'; '.join(bad)}" if bad else f"{row['verdict']}: {row['reason']}"
        lines.append((way != "AWAY", f"{key[0]} | {key[1]} | {levels[0]} -> {levels[1]} | {ref} | {state}"))
        if not bad:
            read.append((row, levels, setter))
    report = [text for _, text in sorted(lines, key=lambda x: x[0])]
    count = {v: sum(r["verdict"] == v for r, _, _ in read) for v in VERDICTS}
    owner = [r["ref_level"] == lv[1] for r, lv, s in read if s == "owner" and r.get("ref_level")]
    report += [f"{len(moved)} moved: {len(read)} read, {len(moved) - len(read)} not read. "
               + ", ".join(f"{n} {v}" for v, n in count.items()) + ".",
               f"Agree with an owner-set level: {sum(owner)} of {len(owner)}. Other references are not agreement."]
    if missing:
        report.append("Not compared (in one run only): " + ", ".join("/".join(k) for k in missing))
    return report, len(read) == len(moved) and not count["wrong"] and not missing


FILLED = ("rubric_old", "rubric_new", "quotes", "verdict", "reason")


def merge(rows, prior):
    """Carry filled fields from prior rows onto rows for the same move; return (rows, kept, dropped)."""
    key = lambda r: (r.get("case"), r.get("criterion"), r.get("old"), r.get("new"))
    filled = {key(r): r for r in prior if any(r.get(f) for f in FILLED)}
    merged = [{**r, **{f: filled[key(r)].get(f, r[f]) for f in FILLED}} if key(r) in filled else r for r in rows]
    current = {key(r) for r in rows}
    dropped = sorted("/".join(map(str, k)) for k in filled if k not in current)
    return merged, len(filled) - len(dropped), dropped


def write_rows(path, rows, overwrite):
    if not overwrite:
        with open(path, "x", encoding="utf-8") as f:  # never overwrite filled rows
            json.dump(rows, f, ensure_ascii=False, indent=1)
        return
    tmp = Path(f"{path}.tmp")
    tmp.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(path)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    i, c = sub.add_parser("init"), sub.add_parser("check")
    for s in (i, c):
        s.add_argument("old")
        s.add_argument("new")
    i.add_argument("-o", "--out", required=True)
    i.add_argument("--ref")
    i.add_argument("--merge", action="store_true", help="rewrite an existing ROWS file, keeping filled rows that still match")
    c.add_argument("rows")
    c.add_argument("--rubric", required=True)
    c.add_argument("--sources", required=True)
    c.add_argument("--levels", required=True, help="comma-separated, in order")
    a = p.parse_args(argv)
    try:
        old, new = load(a.old), load(a.new)
        if a.cmd == "init":
            moved, missing = compare(old, new)
            ref = load(a.ref) if a.ref else {}
            rows = [new_row(k, v, ref) for k, v in sorted(moved.items())]
            merging = a.merge and Path(a.out).exists()
            kept, dropped = 0, []
            if merging:
                rows, kept, dropped = merge(rows, load(a.out))
            write_rows(a.out, rows, merging)
            print(f"{len(rows)} moved, rows in {a.out}; {len(missing)} not compared")
            if merging:
                print(f"Merged: {kept} filled rows kept; dropped (no longer this move): {', '.join(dropped) or 'none'}")
            return 0
        rubric = Path(a.rubric).read_text(encoding="utf-8")
        order = [x.strip() for x in a.levels.split(",")]
        report, ok = check(old, new, load(a.rows), rubric, a.sources, order)
    except (OSError, ValueError, KeyError) as e:
        print(f"moves.py: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    print("\n".join(report))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
