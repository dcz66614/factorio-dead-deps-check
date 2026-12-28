#!/usr/bin/env python3
"""Check Factorio optional/hidden/incompatibility dependencies against a
supplied portal snapshot. No network access.

Snapshot JSON: {"universe": [internal names], "releases":
{target: [[version, factorio_version], ...]},
"units": [{"name": str, "entries": [raw dependency strings]}]}
An entry is dead when its target is absent from universe+builtins, or
present with no factorio_version=="2.1" release satisfying the version
constraint (incompatibility ignores version, per the Factorio wiki).
Dead means only: the optional integration cannot activate, or the
incompatibility guard cannot fire, against a portal install in 2.1.
An off-portal copy (e.g. a locally patched 2.1 zip) is outside
this check: an incompatibility entry still fires against a target
present in the mods folder, and an optional entry whose version
constraint the installed copy fails disables the declarant (wiki).
Default builtins include recycler (split from quality in 2.1.7);
--frozen-builtins reproduces the P176 frozen 5-builtin universe.
The `+` recommended prefix (Factorio 2.1.7 mod-structure docs) is
parsed and reported separately; it is outside the frozen P176
mechanism and never makes a unit F. Builtin version constraints
are assumed satisfied (builtin version tracks the game patch,
unknown from a snapshot) unless --builtin-version is supplied.
Malformed entries/releases fail closed as unparsed/unknown (U).
"""
import argparse, json, math, re, sys
BUILTINS = {"base", "core", "quality", "space-age", "elevated-rails", "recycler"}
FROZEN_BUILTINS = BUILTINS - {"recycler"}
ENTRY = re.compile(r"^\s*(\(\?\)|\?|!|~|\+)?\s*(.+?)\s*(?:(<=|>=|<|>|=)\s*([0-9]+(?:\.[0-9]+)*))?\s*$")

def parse_entry(s):
    if not isinstance(s, str):
        return None
    m = ENTRY.match(s)
    if not m:
        return None
    prefix, name, op, ver = m.groups()
    # A name containing operator characters means a malformed
    # constraint (e.g. ">= abc", "!= 1.0", trailing junk): unparsed,
    # never a dead-absent target. Bare prefixes are unparsed too.
    if not name or name in ("?", "!", "~", "+", "(?)") or any(c in name for c in "<>=!?~+") or name.startswith("("):
        return None
    if op and not ver:
        return None
    return {"raw": s, "prefix": prefix or "", "target": name, "op": op, "version": ver}

def vsat(ver, op, want):
    if not op:
        return True
    try:
        a = tuple(int(x) for x in str(ver).split("."))
        b = tuple(int(x) for x in str(want).split("."))
    except ValueError:
        return False
    n = max(len(a), len(b)); a += (0,) * (n - len(a)); b += (0,) * (n - len(b))
    return {"<": a < b, "<=": a <= b, "=": a == b, ">=": a >= b, ">": a > b}[op]

def entry_status(e, universe, releases, builtins, case_insensitive=False, builtin_version=None):
    t = e["target"]
    builtin = t if t in builtins else None
    if builtin is None and case_insensitive:
        bm = [b for b in builtins if b.lower() == t.lower()]
        builtin = bm[0] if len(bm) == 1 else None
    if builtin is not None:
        if e["prefix"] == "!" or not e["op"] or builtin_version is None:
            return "live"
        if not isinstance(builtin_version, str) or not re.fullmatch(r"[0-9]+(\.[0-9]+)*", builtin_version):
            return "unknown"  # malformed builtin version (incl. ""): fail closed, never dead
        return "live" if vsat(builtin_version, e["op"], e["version"]) else "dead_version"
    key = t
    if t not in universe:
        if case_insensitive:
            matches = [n for n in universe if n.lower() == t.lower()]
            if len(matches) > 1:
                return "unknown"  # ambiguous case-insensitive match: fail closed
            if len(matches) != 1:
                return "dead_absent"
            key = matches[0]
        else:
            return "dead_absent"
    rels = releases.get(key)
    if not isinstance(rels, list) or not rels:
        return "unknown"
    valid = [r for r in rels if isinstance(r, (list, tuple)) and len(r) == 2
             and isinstance(r[0], str) and re.fullmatch(r"[0-9]+(\.[0-9]+)*", r[0])
             and isinstance(r[1], str) and re.fullmatch(r"[0-9]+(\.[0-9]+)+", r[1])]
    if len(valid) != len(rels):
        return "unknown"  # any malformed release row: fail closed, never dead
    for r in valid:
        if r[1] == "2.1" and (e["prefix"] == "!" or vsat(r[0], e["op"], e["version"])):
            return "live"
    return "dead_version"

def classify(unit, universe, releases, builtins=BUILTINS, case_insensitive=False, builtin_version=None):
    if not isinstance(unit, dict) or not isinstance(unit.get("name"), str) or not isinstance(unit.get("entries", []), list):
        return {"name": unit.get("name") if isinstance(unit, dict) else None, "class": "U",
                "entries": [], "unparsed": ["<malformed unit>"], "recommended": [],
                "optional_F": False, "absent_any_F": False}
    entries, unparsed, recommended = [], [], []
    for s in unit.get("entries") or []:
        p = parse_entry(s)
        if p is None:
            unparsed.append(s); continue
        if p["prefix"] == "+":
            recommended.append(p)
        elif p["prefix"] in ("?", "(?)", "!") and p["target"] != unit.get("name"):
            entries.append({**p, "status": entry_status(p, universe, releases, builtins, case_insensitive, builtin_version)})
    dead = [e for e in entries if e["status"].startswith("dead")]
    cls = "F" if dead else ("U" if unparsed or any(e["status"] == "unknown" for e in entries) else "N")
    return {"name": unit.get("name"), "class": cls, "entries": entries, "unparsed": unparsed,
            "recommended": recommended,
            "optional_F": any(e["status"].startswith("dead") and e["prefix"] in ("?", "(?)") for e in entries),
            "absent_any_F": any(e["status"] == "dead_absent" for e in entries)}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--snapshot", required=True, help="supplied snapshot JSON (no network)")
    ap.add_argument("--mod", help="check one unit by name; default: aggregate all units")
    ap.add_argument("--frozen-builtins", action="store_true", help="5-builtin frozen P176 universe (no recycler)")
    ap.add_argument("--case-insensitive", action="store_true", help="resolve absent targets case-insensitively when unique")
    ap.add_argument("--timeout", type=float, default=20.0, help="explicit timeout seconds (validated; snapshot mode makes no network calls)")
    ap.add_argument("--builtin-version", help="evaluate builtin version constraints against this game version (default: assumed satisfied)")
    a = ap.parse_args(argv)
    if not math.isfinite(a.timeout) or a.timeout <= 0:
        ap.error("--timeout must be a finite positive number")
    try:
        with open(a.snapshot, encoding="utf-8") as fh:
            snap = json.load(fh)
        assert isinstance(snap["universe"], list) and all(isinstance(x, str) for x in snap["universe"])
        universe = set(snap["universe"]); releases = snap["releases"]; units = snap["units"]
        assert isinstance(releases, dict) and isinstance(units, list)
        assert all(isinstance(u, dict) and isinstance(u.get("name"), str) and isinstance(u.get("entries", []), list) and all(isinstance(e, str) for e in u.get("entries", [])) for u in units)
        if a.builtin_version is not None and not re.fullmatch(r"[0-9]+(\.[0-9]+)*", a.builtin_version):
            raise ValueError("bad --builtin-version")
    except Exception as e:
        print(f"error: bad snapshot: {e}", file=sys.stderr); return 2
    builtins = FROZEN_BUILTINS if a.frozen_builtins else BUILTINS
    if a.mod:
        sel = [u for u in units if u.get("name") == a.mod]
        if len(sel) != 1:
            print(f"error: mod {a.mod!r} found {len(sel)} times", file=sys.stderr); return 2
        print(json.dumps(classify(sel[0], universe, releases, builtins, a.case_insensitive, a.builtin_version), indent=1))
        return 0
    out = [classify(u, universe, releases, builtins, a.case_insensitive, a.builtin_version) for u in units]
    agg = {"n": len(out), "F": sum(u["class"] == "F" for u in out),
           "N": sum(u["class"] == "N" for u in out), "U": sum(u["class"] == "U" for u in out),
           "optional_F": sum(u["optional_F"] for u in out),
           "absent_any_F": sum(u["absent_any_F"] for u in out),
           "entries": sum(len(u["entries"]) for u in out),
           "dead_entries": sum(1 for u in out for e in u["entries"] if e["status"].startswith("dead")),
           "absent_entries": sum(1 for u in out for e in u["entries"] if e["status"] == "dead_absent"),
           "dead_version_entries": sum(1 for u in out for e in u["entries"] if e["status"] == "dead_version"),
           "unknown_entries": sum(1 for u in out for e in u["entries"] if e["status"] == "unknown"),
           "unparsed_entries": sum(len(u["unparsed"]) for u in out),
           "recommended_entries": sum(len(u["recommended"]) for u in out)}
    print(json.dumps(agg, indent=1))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
