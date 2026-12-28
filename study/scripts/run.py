#!/usr/bin/env python3
import hashlib, json, re, sys, time, urllib.request, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path.home() / "workspace/p176-silent-contract"
RAW = ROOT / "raw"
BUILTINS = {"base", "core", "quality", "space-age", "elevated-rails"}
ENTRY = re.compile(r"^\s*(\(\?\)|\?|!|~)?\s*(.+?)\s*(?:(<=|>=|<|>|=)\s*([0-9]+(?:\.[0-9]+)*))?\s*$")
UA = {"User-Agent": "p176-silent-contract-research/1.0 (deterministic pilot; contact via portal)"}

def fetch_json(url, retries=1):
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                raise SystemExit("429 HARD STOP from mods.factorio.com")
            if e.code == 404:
                return None
            if attempt == retries:
                return {"__error__": f"http{e.code}"}
        except Exception as e:
            if attempt == retries:
                return {"__error__": type(e).__name__}
        time.sleep(1.0)

def parse_entry(s):
    m = ENTRY.match(s or "")
    if not m:
        return None
    prefix, name, op, ver = m.groups()
    if op and not ver:
        return None
    return {"raw": s, "prefix": prefix or "", "target": name, "op": op, "version": ver}

def supported(entries, self_name):
    out, unparsed = [], []
    for s in entries or []:
        p = parse_entry(s)
        if p is None:
            unparsed.append(s); continue
        if p["prefix"] in ("?", "(?)", "!") and p["target"] != self_name:
            out.append(p)
    return out, unparsed

def vtuple(v):
    return tuple(int(x) for x in v.split("."))

def vsat(ver, op, want):
    if not op:
        return True
    a, b = vtuple(ver), vtuple(want)
    n = max(len(a), len(b)); a += (0,) * (n - len(a)); b += (0,) * (n - len(b))
    return {"<": a < b, "<=": a <= b, "=": a == b, ">=": a >= b, ">": a > b}[op]

def entry_status(e, universe, target_releases):
    """target_releases: list of (version, factorio_version) or None if fetch failed.
    Returns 'dead_absent'|'dead_version'|'live'|'unknown'"""
    t = e["target"]
    if t in BUILTINS:
        return "live"
    if t not in universe:
        return "dead_absent"
    if target_releases is None:
        return "unknown"
    if not target_releases or all(fv is None for _, fv in target_releases):
        return "unknown"
    for ver, fv in target_releases:
        if fv == "2.1" and (e["prefix"] == "!" or vsat(ver, e["op"], e["version"])):
            return "live"
    return "dead_version"

def classify(unit, universe, releases_by_target):
    statuses = []
    for e in unit["entries"]:
        st = entry_status(e, universe, releases_by_target.get(e["target"], None)
                          if e["target"] in universe and e["target"] not in BUILTINS else [])
        statuses.append({**e, "status": st})
    dead = [s for s in statuses if s["status"].startswith("dead")]
    if dead:
        cls = "F"
    elif unit.get("unparsed") or any(s["status"] == "unknown" for s in statuses):
        cls = "U"
    else:
        cls = "N"
    return {"name": unit["name"], "class": cls, "entries": statuses,
            "unparsed": unit.get("unparsed", []),
            "absent_only_F": any(s["status"] == "dead_absent" for s in statuses),
            "optional_F": any(s["status"].startswith("dead") and s["prefix"] in ("?", "(?)") for s in statuses),
            "version_F": any(s["status"] == "dead_version" for s in statuses)}

def controls():
    U = {"live-mod", "old-mod", "ver-mod"} | BUILTINS
    rel = {"live-mod": [("1.2.0", "2.1")], "old-mod": [("3.0.0", "1.1")],
           "ver-mod": [("1.0.0", "2.1")]}
    cases = [
        ("? gone-mod", "F"), ("? live-mod", "N"), ("? old-mod", "F"),
        ("! old-mod >= 9.9", "F"), ("! live-mod", "N"), ("(?) gone-mod", "F"),
        ("? base", "N"), ("? quality", "N"), ("? ver-mod >= 2.0", "F"),
        ("? ver-mod >= 1.0", "N"), ("live-mod", "N"), ("? live-mod < 2.0", "N"),
    ]
    ok = 0
    for raw, want in cases:
        ents, unp = supported([raw], "self-mod")
        unit = {"name": "self-mod", "entries": ents, "unparsed": unp}
        got = classify(unit, U, rel)["class"] if ents else "N"  # hard-only => not eligible, N control
        ok += (got == want)
    return ok, len(cases)

def get_releases(targets, universe, cache_file):
    cache = {}
    if cache_file.exists():
        cache = json.loads(cache_file.read_text())
    need = [t for t in sorted(targets) if t in universe and t not in BUILTINS and t not in cache]
    def one(t):
        d = fetch_json(f"https://mods.factorio.com/api/mods/{urllib.parse.quote(t, safe='')}/full")
        if d is None or "__error__" in (d or {}):
            return t, None
        rels = []
        for r in d.get("releases") or []:
            ij = r.get("info_json") or {}
            rels.append([r.get("version"), ij.get("factorio_version")])
        return t, {"releases": rels, "deprecated": bool(d.get("deprecated"))}
    if need:
        with ThreadPoolExecutor(max_workers=8) as ex:
            for t, v in ex.map(one, need):
                cache[t] = v
        cache_file.write_text(json.dumps(cache))
    return {t: (None if cache.get(t) is None else [tuple(x) for x in cache[t]["releases"]])
            for t in targets}, cache

def summarize(units):
    F = sum(u["class"] == "F" for u in units); N = sum(u["class"] == "N" for u in units)
    U = sum(u["class"] == "U" for u in units)
    return {"n": len(units), "F": F, "N": N, "U": U, "conclusive": F + N,
            "bounds": [f"{F}/{len(units)}", f"{F+U}/{len(units)}"],
            "absent_only_F": sum(u["absent_only_F"] for u in units),
            "optional_F": sum(u["optional_F"] for u in units),
            "version_F": sum(u["version_F"] for u in units),
            "entries": sum(len(u["entries"]) for u in units),
            "dead_entries": sum(1 for u in units for e in u["entries"] if e["status"].startswith("dead")),
            "absent_entries": sum(1 for u in units for e in u["entries"] if e["status"] == "dead_absent"),
            "dead_version_entries": sum(1 for u in units for e in u["entries"] if e["status"] == "dead_version")}

def main():
    phase = sys.argv[1] if len(sys.argv) > 1 else "pilot"
    list_file = RAW / "mod_list.json"
    if list_file.exists():
        lst = json.loads(list_file.read_text())
    else:
        lst = fetch_json("https://mods.factorio.com/api/mods?page_size=max")
        list_file.write_text(json.dumps(lst))
    results = lst.get("results") or []
    names = sorted({r["name"] for r in results if r.get("name")})
    universe = set(names) | BUILTINS
    order = sorted(names, key=lambda n: hashlib.sha256(f"p176:{n}".encode()).hexdigest())
    print(f"list results={len(results)} distinct names={len(names)} universe={len(universe)}")

    elig_file = RAW / "eligible.json"
    if elig_file.exists():
        saved = json.loads(elig_file.read_text())
        eligible, walked = saved["eligible"], saved["walked"]
    else:
        cand = [r for r in results if ((r.get("latest_release") or {}).get("info_json") or {}).get("factorio_version") == "2.1"]
        cand_names = sorted({r["name"] for r in cand},
                            key=lambda n: hashlib.sha256(f"p176:{n}".encode()).hexdigest())
        latest_ver = {r["name"]: (r.get("latest_release") or {}).get("version") for r in cand}
        print(f"candidates fv2.1={len(cand_names)}")
        eligible, walked = [], 0
        B = 64
        while len(eligible) < 276 and walked < min(3000, len(cand_names)):
            batch = cand_names[walked:walked + B]
            with ThreadPoolExecutor(max_workers=8) as ex:
                datas = list(ex.map(lambda n: fetch_json(
                    f"https://mods.factorio.com/api/mods/{urllib.parse.quote(n, safe='')}/full"), batch))
            for name, d in zip(batch, datas):
                if len(eligible) >= 276 or walked >= 3000:
                    break
                walked += 1
                if not d or "__error__" in d:
                    continue
                rels = d.get("releases") or []
                lr = next((r for r in rels if r.get("version") == latest_ver.get(name)), None) \
                    or (max(rels, key=lambda r: r.get("released_at") or "") if rels else {})
                ij = lr.get("info_json") or {}
                if ij.get("factorio_version") != "2.1":
                    continue
                ents, unp = supported(ij.get("dependencies"), name)
                if ents:
                    eligible.append({"name": name, "version": lr.get("version"),
                                     "entries": ents, "unparsed": unp,
                                     "deprecated": bool(d.get("deprecated"))})
            print(f"walked={walked} eligible={len(eligible)}", flush=True)
        elig_file.write_text(json.dumps({"eligible": eligible, "walked": walked}))
    print(f"walked={walked} eligible={len(eligible)} additional={max(0, len(eligible)-36)}")

    ok, tot = controls()
    print(f"controls {ok}/{tot}")

    def run_units(units, tag):
        targets = {e["target"] for u in units for e in u["entries"]}
        rel, cache = get_releases(targets, universe, RAW / "target_cache.json")
        classified = [classify(u, universe, rel) for u in units]
        for c in classified:
            c["deprecated_targets"] = [e["target"] for e in c["entries"]
                                       if (cache.get(e["target"]) or {}).get("deprecated")]
        (RAW / f"{tag}_units.json").write_text(json.dumps(classified, indent=1))
        s = summarize(classified)
        print(tag, json.dumps(s))
        for c in classified:
            if c["class"] == "F":
                print(" F", c["name"], [(e["raw"], e["status"]) for e in c["entries"] if e["status"].startswith("dead")])
        return classified, s

    pilot, ps = run_units(eligible[:36], "pilot")
    # replay 6: refetch declarants + targets fresh, compare
    replay_ok = 0
    for c in pilot[:6]:
        d = fetch_json(f"https://mods.factorio.com/api/mods/{urllib.parse.quote(c['name'], safe='')}/full")
        rels = (d or {}).get("releases") or []
        lr = next((r for r in rels if r.get("version") == eligible[pilot.index(c)].get("version")), None) \
            or (max(rels, key=lambda r: r.get("released_at") or "") if rels else {})
        ij = lr.get("info_json") or {}
        ents, unp = supported(ij.get("dependencies"), c["name"])
        targets = {e["target"] for e in ents}
        rel = {}
        for t in targets:
            if t in universe and t not in BUILTINS:
                dd = fetch_json(f"https://mods.factorio.com/api/mods/{urllib.parse.quote(t, safe='')}/full")
                rel[t] = None if (dd is None or "__error__" in (dd or {})) else [
                    (r.get("version"), (r.get("info_json") or {}).get("factorio_version"))
                    for r in dd.get("releases") or []]
        rc = classify({"name": c["name"], "entries": ents, "unparsed": unp}, universe, rel)
        same = rc["class"] == c["class"] and [e["raw"] for e in rc["entries"]] == [e["raw"] for e in c["entries"]]
        replay_ok += same
        print("replay", c["name"], c["class"], rc["class"], same)
    print(f"replay {replay_ok}/6")

    go = (ps["F"] >= 3 and ps["conclusive"] >= 33 and len(eligible) >= 276
          and ok == tot and replay_ok == 6)
    summary = {"mechanism": "Factorio 2.1 optional/hidden/incompatibility dependency dead (absent or no 2.1-compatible release)",
               "list_results": len(results), "distinct_names": len(names), "universe": len(universe),
               "walked": walked, "eligible_collected": len(eligible),
               "additional_pool": max(0, len(eligible) - 36), "pilot": ps,
               "controls": f"{ok}/{tot}", "replay": f"{replay_ok}/6", "GO": go}
    if go and phase in ("all", "main"):
        main_units, ms = run_units(eligible[36:276], "main")
        summary["main"] = ms
    (ROOT / "summary.json").write_text(json.dumps(summary, indent=1))
    print("GO" if go else "NO-GO", json.dumps(summary))

if __name__ == "__main__":
    main()
