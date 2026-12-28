# P176 Final Review Brief r3 (Gemini Neon High, parent sends, same conversation round 3)

Verify independently, think independently, do not agree by
default, use live browsing with URL + read date or mark
unverified. End with exactly one line:
FINAL_VERDICT: PASS / REVISE / FAIL.

Study: Factorio 2.1 declarants whose optional `?` / hidden
`(?)` / incompatibility `!` dependency is dead in the frozen
2026-12-27 portal snapshot (target absent from 26,588 portal
names + builtins, or present with no 2.1-compatible release
satisfying the constraint; incompatibility ignores version).

Headline order r3 (proven before unverified): proven
recycler-corrected optional/hidden 51/240 (21.3%) first; proven
all-prefix 90/240 (37.5%); frozen protocol 92/240 (38.3%,
Wilson 32.41%-44.62% model-based reordering, frozen frame);
case-insensitive sensitivity last (50/240 optional, 89/240
all-prefix; game case-sensitivity unverified). Pilot proven
optional 8/36, all-prefix 14/36; case sensitivity 7/36, 13/36.

r3 changes to challenge: (1) proven recycler correction split
from unverified case sensitivity everywhere (headline, paper
table, summary.json proven_recycler_correction). (2) CLI
fail-closed hardening: ambiguous case-insensitive match -> U,
any malformed release row -> U (never dead), duplicate-prefix
entries unparsed -> U, malformed unit -> U; absent_only_F
renamed absent_any_F (it was any-absent, not only-absent).
(3) `+` recommended prefix outside frozen estimand, count
unknown; incompatibility-only 39/240 (38 present-but-old /
1 absent) migration semantics; owner sensitivity 199 owners,
excl. largest corrected 77/228. (4) verify.py recounts proven
split + CLI edge cases; tests expanded. Challenge estimand
limits, local-zip semantics, CLI correctness, verify coverage.

Files: BRIEF.md, RESULTS.md, PILOT_PROTOCOL.md, NOVELTY.md,
TAXONOMY_AUDIT.md, summary.json, paper.tex,
factorio_dead_deps_check.py, test_cli.py, verify.py.

请使用谷歌云盘以及任何需要的插件，如果有了的话就算了。
