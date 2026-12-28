#!/usr/bin/env python3
"""Recount P176 from raw study files; assert summary/docs/paper agree."""
import argparse, collections, hashlib, json, math, os, pathlib, sys
_ap = argparse.ArgumentParser(description=__doc__)
_ap.add_argument("--establishment-dir", default=os.environ.get("P176_ESTABLISHMENT_DIR"),
                 help="establishment dir (default: parent of scripts/, or $P176_ESTABLISHMENT_DIR)")
_ap.add_argument("--study-dir", default=os.environ.get("P176_STUDY_DIR"),
                 help="raw study dir (default: ~/workspace/p176-silent-contract, or $P176_STUDY_DIR)")
_args = _ap.parse_args()
EST = pathlib.Path(_args.establishment_dir).expanduser() if _args.establishment_dir else pathlib.Path(__file__).resolve().parents[1]
STU = pathlib.Path(_args.study_dir).expanduser() if _args.study_dir else (pathlib.Path(__file__).resolve().parents[1] / "study")
sys.path.insert(0, str(EST / "src"))
import factorio_dead_deps_check as cli
checks = []
def ck(name, cond):
    checks.append((name, bool(cond)))
    if not cond: print("FAIL", name)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
S = json.loads((EST / "summary.json").read_text())
raw = STU / "raw"
ck("protocol hash", sha(STU/"PILOT_PROTOCOL.md") == S["snapshot"]["protocol_sha256"])
ck("list hash", sha(raw/"mod_list.json") == S["snapshot"]["list_snapshot_sha256"])
ck("eligible hash", sha(raw/"eligible.json") == S["snapshot"]["eligible_sha256"])
ck("cache hash", sha(raw/"target_cache.json") == S["snapshot"]["target_cache_sha256"])
ck("pilot units hash", sha(raw/"pilot_units.json") == S["snapshot"]["pilot_units_sha256"])
ck("main units hash", sha(raw/"main_units.json") == S["snapshot"]["main_units_sha256"])
lst = json.loads((raw/"mod_list.json").read_text())["results"]
names = sorted({r["name"] for r in lst}); universe = set(names)
ck("list 26588", len(lst) == 26588 and len(names) == 26588)
ck("candidates 8483", sum(1 for r in lst if ((r.get("latest_release") or {}).get("info_json") or {}).get("factorio_version") == "2.1") == 8483)
cache = json.loads((raw/"target_cache.json").read_text())
releases = {t: (v["releases"] if v else None) for t, v in cache.items()}
# tarantulator and mega were absent-frozen (case variants), never fetched;
# supplement both from the frozen list latest release. mega latest is
# 0.0.4/fv1.0 released 2020-09-06, predating 2.1, so no 2.1 release exists.
for _nm in ["tarantulator", "mega"]:
    _r = next(r for r in lst if r["name"] == _nm)
    releases[_nm] = [[_r["latest_release"]["version"], _r["latest_release"]["info_json"]["factorio_version"]]]
_mega = next(r for r in lst if r["name"] == "mega")
ck("mega supplement dead-version basis", releases["mega"] == [["0.0.4", "1.0"]]
   and _mega["latest_release"]["released_at"] < "2026-10-23")
def agg(tag, **kw):
    d = json.loads((raw/f"{tag}_units.json").read_text())
    us = [{"name": u["name"], "entries": [e["raw"] for e in u["entries"]]} for u in d]
    out = [cli.classify(u, universe, releases, **kw) for u in us]
    return d, {"n": len(out), "F": sum(u["class"]=="F" for u in out),
      "N": sum(u["class"]=="N" for u in out), "U": sum(u["class"]=="U" for u in out),
      "optional_F": sum(u["optional_F"] for u in out),
      "absent_any_F": sum(u["absent_any_F"] for u in out),
      "entries": sum(len(u["entries"]) for u in out),
      "dead_entries": sum(1 for u in out for e in u["entries"] if e["status"].startswith("dead")),
      "absent_entries": sum(1 for u in out for e in u["entries"] if e["status"]=="dead_absent"),
      "dead_version_entries": sum(1 for u in out for e in u["entries"] if e["status"]=="dead_version"),
      "unknown_entries": sum(1 for u in out for e in u["entries"] if e["status"]=="unknown"),
      "unparsed_entries": sum(len(u["unparsed"]) for u in out)}
pd_, pf = agg("pilot", builtins=cli.FROZEN_BUILTINS)
md, mf = agg("main", builtins=cli.FROZEN_BUILTINS)
_, pc = agg("pilot", case_insensitive=True)
_, mc = agg("main", case_insensitive=True)
_, mr = agg("main")
_, mcase = agg("main", builtins=cli.FROZEN_BUILTINS, case_insensitive=True)
for k in ["n","F","N","U","entries","dead_entries","absent_entries","dead_version_entries","optional_F","absent_any_F"]:
    ck(f"pilot frozen {k}", pf[k] == S["pilot_frozen"][k])
    ck(f"main frozen {k}", mf[k] == S["main_frozen"][k])
ck("pilot corrected F/opt", (pc["F"], pc["optional_F"], pc["N"], pc["U"]) == (13, 7, 23, 0))
ck("main corrected", (mc["F"], mc["N"], mc["U"], mc["optional_F"], mc["absent_any_F"], mc["dead_entries"], mc["absent_entries"], mc["dead_version_entries"]) == (89, 151, 0, 50, 9, 261, 18, 243)
   and S["corrected"]["main"]["dead_entries"] == 261 and S["corrected"]["main"]["dead_version_entries"] == 243)
ck("recycler-only proven", (mr["F"],mr["optional_F"],mr["absent_any_F"],mr["dead_entries"],mr["absent_entries"])==(90,51,10,263,21) and S["proven_recycler_correction"]["main"]["optional_F"]==51)
ck("case-only 91", mcase["F"] == 91)
ck("incompat-only main 39", sum(1 for u in md if u["class"]=="F" and not u["optional_F"]) == 39)
ck("distinct dead targets 211", len({e["target"] for u in md for e in u["entries"] if e["status"].startswith("dead")}) == 211)
owner = {r["name"]: r.get("owner") for r in lst}
ck("F owners 76 max12", len({owner.get(u["name"]) for u in md if u["class"]=="F"}) == 76
   and collections.Counter(owner.get(u["name"]) for u in md if u["class"]=="F").most_common(1)[0][1] == 12)
def wilson(k, n):
    z=1.959964; p=k/n; d=1+z*z/n; c=(p+z*z/(2*n))/d
    h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [round(100*(c-h),2), round(100*(c+h),2)]
ck("wilson main frozen", wilson(92,240) == S["main_frozen"]["wilson95_pct"])
ck("wilson main corrected", wilson(89,240) == S["corrected"]["main"]["wilson95_pct"])
for f, needles in [("README.md", ["92/240", "90/240", "51/240", "89/240", "50/240"]),
                   ("RESULTS_SUMMARY.md", ["92/240", "90/240", "51/240", "89/240", "50/240", "14/36"]),
                   ("paper/paper.tex", ["92/240", "90/240", "51/240", "89/240", "50/240", "14/36"]),
                   ("BRIEF_R4.md", ["92/240", "90/240", "51/240", "FINAL_VERDICT", "261"])]:
    t = (EST/f).read_text()
    for nd in needles: ck(f"{f} contains {nd}", nd in t)
ck("no opencode route claim", "no opencode" in S["routes"])

# r2: taxonomy/sensitivity recounts + headline order + disclosures
sens=S["sensitivities"]
def out_of(tag,**kw):
    d=json.loads((raw/f"{tag}_units.json").read_text())
    return d,[cli.classify({"name":u["name"],"entries":[e["raw"] for e in u["entries"]]},universe,releases,**kw) for u in d]
_,mfo=out_of("main",builtins=cli.FROZEN_BUILTINS)
_,mco=out_of("main",case_insensitive=True)
ck("incompat split", (sum(1 for u in mco if u["class"]=="F" and not u["optional_F"]),
  sum(1 for u in mco if u["class"]=="F" and not u["optional_F"] and any(e["prefix"]=="!" and e["status"]=="dead_version" for e in u["entries"]) and not any(e["prefix"]=="!" and e["status"]=="dead_absent" for e in u["entries"])),
  sum(1 for u in mco if u["class"]=="F" and not u["optional_F"] and any(e["prefix"]=="!" and e["status"]=="dead_absent" for e in u["entries"])))
  == (sens["incompatibility_only_main"],sens["incompatibility_only_present_old_main"],sens["incompatibility_only_absent_main"]))
ck("owners", len({owner.get(u["name"]) for u in mco})==sens["main_distinct_owners"]
   and len({owner.get(u["name"]) for u in mco if u["class"]=="F"})==sens["main_F_owners_corrected"])
big=collections.Counter(owner.get(u["name"]) for u in mco if u["class"]=="F").most_common(1)[0][0]
for out,key in [(mco,"excl_largest_owner_corrected"),(mfo,"excl_largest_owner_frozen")]:
    sub=[u for u in out if owner.get(u["name"])!=big]
    ck(key, f"{sum(u['class']=='F' for u in sub)}/{len(sub)}"==sens[key])
ck("entry mix", dict(collections.Counter(e["prefix"] for u in mco for e in u["entries"]))==sens["entry_mix_main"])
ck("dead by prefix corrected", dict(collections.Counter(e["prefix"] for u in mco for e in u["entries"] if e["status"].startswith("dead")))==sens["dead_by_prefix_corrected"])
ck("deprecated entries", sum(len(u.get("deprecated_targets",[])) for u in md)==sens["deprecated_target_entries_main"])
for f in ["README.md","RESULTS_SUMMARY.md","paper/paper.tex"]:
    tx=(EST/f).read_text()
    ck(f"{f} headline order proven 51 before frozen 92", -1 < tx.find("51/240") < tx.find("92/240"))
    ck(f"{f} incompat split", "38 present-but-old" in tx)
for f in ["README.md","TAXONOMY_AUDIT.md","NOVELTY.md"]:
    ck(f"{f} recommended disclosure", "recommended" in (EST/f).read_text())
ck("paper bib 2.1.7", "lua-api.factorio.com/2.1.7" in (EST/"paper/paper.tex").read_text())
ck("cli recommended parse", cli.classify({"name":"s","entries":["+ gone"]},set(),{})["class"]=="N")
ck("cli malformed U", cli.classify({"name":"s","entries":["? mod >= abc"]},set(),{})["class"]=="U")

ck("cli ambiguous case U", cli.classify({"name":"s","entries":["? MOD"]}, {"Mod","mod"}, {"Mod":[["1.0","2.1"]],"mod":[["1.0","2.1"]]}, case_insensitive=True)["class"]=="U")
ck("cli malformed release row U not dead", cli.classify({"name":"s","entries":["? live-mod"]}, {"live-mod"}, {"live-mod":[["3.0","1.1"],["bad","x"]]})["class"]=="U")
ck("cli duplicate prefix U", cli.classify({"name":"s","entries":["~ ? gone"]}, set(), {})["class"]=="U")
ck("cli malformed unit U", cli.classify({"name":"s","entries":"? gone"}, set(), {})["class"]=="U")
ck("paper optional label not only", "Optional/hidden F" in (EST/"paper/paper.tex").read_text())

# r4: unknown==0 everywhere, hash-walk/split, strata, proven owners/CI, wording
for _tag, _kw in [("pilot", dict(builtins=cli.FROZEN_BUILTINS)), ("main", dict(builtins=cli.FROZEN_BUILTINS)),
                  ("pilot", {}), ("main", {}), ("pilot", dict(case_insensitive=True)), ("main", dict(case_insensitive=True))]:
    _, _a = agg(_tag, **_kw)
    ck(f"unknown==0 {_tag} {_kw}", _a["unknown_entries"] == 0 and _a["unparsed_entries"] == 0 and _a["U"] == 0)
ck("frozen universe 26589 explain", len(universe | cli.FROZEN_BUILTINS) == S["snapshot"]["frozen_universe"] == 26589
   and universe & cli.FROZEN_BUILTINS == {"base", "quality", "space-age", "elevated-rails"}
   and len(universe | cli.BUILTINS) == S["snapshot"]["proven_universe"] == 26590)
_cands = [r["name"] for r in lst if ((r.get("latest_release") or {}).get("info_json") or {}).get("factorio_version") == "2.1"]
_order = sorted(_cands, key=lambda n: hashlib.sha256(("p176:" + n).encode()).hexdigest())
_elig = json.loads((raw / "eligible.json").read_text()); _enames = [e["name"] for e in _elig["eligible"]]
ck("hash walk 609", len(_cands) == 8483 and _elig["walked"] == 609 and set(_enames) <= set(_order[:609])
   and max(_order.index(n) for n in _enames) == 608)
ck("eligible hash order + split", _enames == [n for n in _order if n in set(_enames)]
   and [u["name"] for u in json.loads((raw/"pilot_units.json").read_text())] == _enames[:36]
   and [u["name"] for u in json.loads((raw/"main_units.json").read_text())] == _enames[36:276])
_emap = {e["name"]: e for e in _elig["eligible"]}
ck("unit entries match eligible", all([e["raw"] for e in u["entries"]] == [e["raw"] for e in _emap[u["name"]]["entries"]]
   for _t in ["pilot", "main"] for u in json.loads((raw/f"{_t}_units.json").read_text())))
def _strata(tag, ci=False, **kw):
    _, _o = out_of(tag, case_insensitive=ci, **kw); cats = collections.Counter(); units = collections.Counter()
    for u in _o:
        seen = set()
        for e in u["entries"]:
            if e["status"] != "dead_version": continue
            k = e["target"]
            if k not in universe and ci:
                m = [n for n in universe if n.lower() == k.lower()]
                if len(m) == 1: k = m[0]
            fvs = [r[1] for r in releases[k]]; mx = max(fvs, key=lambda s: tuple(int(x) for x in s.split(".")))
            assert "2.1" not in fvs
            cat = "max_fv_2.0" if mx == "2.0" else "max_fv_le_1.1"
            cats[cat] += 1; seen.add(cat)
        for c in seen: units[c] += 1
    return cats, units
_st = S["sensitivities"]["dead_version_strata"]
for _key, _tag, _kw in [("main_frozen", "main", dict(builtins=cli.FROZEN_BUILTINS)),
                        ("main_proven", "main", {}), ("main_corrected", "main", dict(ci=True))]:
    _c, _u = _strata(_tag, **_kw)
    ck(f"strata {_key}", _c["max_fv_2.0"] == _st[_key]["max_fv_2.0"] and _c["max_fv_le_1.1"] == _st[_key]["max_fv_le_1.1"]
       and _u["max_fv_2.0"] == _st[_key]["units_max_fv_2.0"] and _u["max_fv_le_1.1"] == _st[_key]["units_max_fv_le_1.1"])
_c, _u = _strata("pilot", builtins=cli.FROZEN_BUILTINS)
ck("strata pilot", (_c["max_fv_2.0"], _c["max_fv_le_1.1"]) == (16, 6))
_, _po = out_of("main")
ck("proven owners", len({owner.get(u["name"]) for u in _po if u["class"] == "F"}) == sens["main_F_owners_proven"] == 74
   and len({owner.get(u["name"]) for u in _po if u["optional_F"]}) == sens["main_optional_F_owners_proven"] == 49)
_bigunits = [u for u in _po if owner.get(u["name"]) == "enragedbaldrick"]
ck("largest owner split", (len(_bigunits), sum(u["class"] == "F" for u in _bigunits),
   sum(u["optional_F"] for u in _bigunits)) == (12, 12, 0) and sens["largest_owner"]["incompatibility_only_F"] == 12)
for _o, _key, _okey in [(_po, "excl_largest_owner_proven", "excl_largest_owner_proven_optional"),
                        (mco, "excl_largest_owner_corrected", "excl_largest_owner_corrected_optional"),
                        (mfo, "excl_largest_owner_frozen", "excl_largest_owner_frozen_optional")]:
    _sub = [u for u in _o if owner.get(u["name"]) != "enragedbaldrick"]
    ck(_key, f"{sum(u['class']=='F' for u in _sub)}/{len(_sub)}" == sens[_key]
       and f"{sum(u['optional_F'] for u in _sub)}/{len(_sub)}" == sens[_okey])
ck("wilson proven", wilson(51, 240) == S["proven_recycler_correction"]["main"]["optional_wilson95_pct"] == [16.55, 26.86]
   and wilson(90, 240) == S["proven_recycler_correction"]["main"]["wilson95_pct"] == [31.62, 43.78]
   and wilson(50, 240) == S["corrected"]["main"]["optional_wilson95_pct"] == [16.17, 26.41])
ck("migration context", S["sensitivities"]["migration_context"]["factorio_2.1_stable"] == "2026-10-23"
   and S["sensitivities"]["migration_context"]["days_after_stable"] == 65)
for f in ["README.md", "RESULTS_SUMMARY.md", "TAXONOMY_AUDIT.md", "NOVELTY.md", "paper/paper.tex"]:
    tx = (EST / f).read_text()
    ck(f"{f} no absent-only residue", "absent-only" not in tx and "absent_only" not in tx)
    ck(f"{f} off-portal wording", "off-portal" in tx.lower() and "locally installed old" not in tx.lower())
    ck(f"{f} migration 2026-10-23", "2026-10-23" in tx)
for f in ["README.md", "RESULTS_SUMMARY.md", "paper/paper.tex"]:
    tx = (EST / f).read_text()
    ck(f"{f} proven CI", "16.55" in tx and "31.62" in tx)
ck("cli builtin-version empty U", cli.classify({"name": "s", "entries": ["? base >= 99"]}, set(), {}, builtin_version="")["class"] == "U")

ok = sum(c for _, c in checks)
print(f"{ok}/{len(checks)} PASS")
raise SystemExit(0 if ok == len(checks) else 1)

