# P176 Final Review Brief r4 (Gemini Neon High, parent sends, same conversation round 4)

Verify independently, think independently, do not agree by
default, use live browsing with URL + read date or mark
unverified. End with exactly one line:
FINAL_VERDICT: PASS / REVISE / FAIL.

Study: Factorio 2.1 declarants whose optional `?` / hidden
`(?)` / incompatibility `!` dependency is dead in the frozen
2026-12-27 portal snapshot (target absent from 26,588 portal
names + builtins, or present with no 2.1-compatible release
satisfying the constraint; incompatibility ignores version).
Frozen universe 26,589 = 26,588 + `core` (only frozen builtin
not also a portal name); proven universe 26,590 adds recycler.

Headline (proven before unverified): proven recycler-corrected
optional/hidden 51/240 (21.3%, Wilson 95% 16.55%-26.86%) first;
proven all-prefix 90/240 (37.5%, Wilson 95% 31.62%-43.78%);
frozen protocol 92/240 (38.3%, Wilson 32.41%-44.62%
model-based reordering, frozen frame); case-insensitive
sensitivity last (50/240 optional, Wilson 16.17%-26.41%;
89/240 all-prefix; game case-sensitivity unverified).

r4 changes answering r3: (1) MEGA fixed: verify.py supplements
releases["mega"] from frozen list (latest 0.0.4/fv1.0, released
2020-09-06, predating 2.1); corrected dead entries 261 (not
260), dead-version 243 (not 242), unknown_entries == 0 asserted
for pilot/main x frozen/proven/corrected; summary/RESULTS/
TAXONOMY/paper updated. (2) Proven Wilson CIs above; proven
owners F 74 / optional 49; largest owner enragedbaldrick 12 F
units = 12 incompatibility-only, 0 optional/hidden; excluding
it proven 78/228, optional 51/228 (numerator unchanged),
corrected 77/228 (50/228), frozen 80/228 (53/228).
(3) Migration context: 2.1 stable 2026-10-23 (FFF-449,
https://www.factorio.com/blog/post/fff-449, read 2026-12-27),
snapshot 65 days / about 9 weeks later; dead-version entries
by maximum target factorio_version: main frozen/proven 242 =
120 max 2.0 (77 units) + 122 max <=1.1 (35 units), corrected
243 = 120 + 123, pilot 22 = 16 + 6; no dead-version entry has
a 2.1 target release failing only the version constraint.
(4) absent-only residue removed (absent-any); local-zip
wording replaced by off-portal / locally patched 2.1 zip.
(5) CLI: --builtin-version "" rejected (is not None) and
classify fail-closes malformed builtin version to U, never
false F; aggregate exposes unknown_entries/unparsed_entries
(plus absent/dead-version); snapshot read with utf-8; tests
expanded to 26 (all flags, vsat ops, timeout, bad snapshot).
(6) verify.py: unknown==0, hash-order walk reconstruction
(8,483 candidates, walk 609, eligible order, pilot/main split,
entries match eligible), strata recount, configurable
--establishment-dir/--study-dir (or env vars). `+` recommended
prefix remains outside the frozen estimand, count unknown.

Files: BRIEF.md, RESULTS.md, PILOT_PROTOCOL.md, NOVELTY.md,
TAXONOMY_AUDIT.md, summary.json, paper.tex,
factorio_dead_deps_check.py, test_cli.py, verify.py.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
