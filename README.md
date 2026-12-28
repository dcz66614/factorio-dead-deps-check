# factorio-dead-deps-check (P176)

Dead optional integrations in Factorio 2.1. Proven headline:
**optional/hidden dead 51/240 (21.3%, Wilson 95%
16.55%-26.86%)** after adding the documented sixth builtin
`recycler`; proven all-prefix **90/240 (37.5%, Wilson 95%
31.62%-43.78%)**.
Frozen protocol **92/240 (38.3%, Wilson 95% 32.41%-44.62%
model-based reordering, frozen frame)**. Case-insensitive name
resolution is unverified sensitivity only: 50/240 optional,
89/240 all-prefix. Pilot proven optional 8/36, all-prefix 14/36;
case sensitivity 7/36 and 13/36. The
all-prefix figures include 39/240 incompatibility-only units
(38 present-but-old target, 1 absent), often predecessor-guard
migration semantics rather than rot.

A declarant whose latest release targets Factorio 2.1 declares an
optional (`?`), hidden-optional (`(?)`) or incompatibility (`!`)
dependency that is dead in the frozen portal snapshot: the target is
absent from portal names plus builtins, or present with no
2.1-compatible release satisfying the constraint. The optional
integration cannot activate against a portal install in 2.1; the
incompatibility guard cannot fire against one. This is not a claim
about off-portal copies (e.g. a locally patched zip whose
info.json targets 2.1): an incompatibility entry still fires
against a target present in the mods folder, and an optional
entry whose version constraint an installed copy fails disables
the declarant (Factorio wiki, read 2026-12-27).

## Tool

`src/factorio_dead_deps_check.py` checks a supplied snapshot JSON
(no network): `{"universe": [...], "releases": {target:
[[version, factorio_version]]}, "units": [{"name": ..., "entries":
[raw dependency strings]}]}`.

    python3 src/factorio_dead_deps_check.py --snapshot snap.json
    python3 src/factorio_dead_deps_check.py --snapshot snap.json --mod NAME
    python3 src/factorio_dead_deps_check.py --snapshot snap.json --frozen-builtins --case-insensitive

Default builtins include `recycler` (split from `quality` in
2.1.7); `--frozen-builtins` reproduces the frozen 5-builtin study
universe. The `+` recommended prefix (Factorio 2.1.7 mod-structure
docs, read 2026-12-27) is parsed and reported separately, never
F: it is outside the frozen mechanism, `+`-only declarants were
not eligible, and their count is unknown from stored units.
Unknown/malformed target releases and malformed entries fail
closed as U. Builtin version constraints are assumed satisfied
(builtin version tracks the game patch) unless
`--builtin-version` is supplied. `--timeout` is explicit and
validated finite-positive (snapshot mode makes no network calls).

Estimand: eligible 2.1 declarants in the frozen 2026-12-27
snapshot only (26,588 portal names; frozen universe 26,589 =
26,588 + `core`, the only frozen builtin not also a portal name;
proven universe 26,590 adds `recycler`; 8,483 candidates with
latest factorio_version 2.1; hash-order walk 609 -> 276 eligible).
Factorio 2.1 went stable 2026-10-23 (FFF-449,
https://www.factorio.com/blog/post/fff-449, read 2026-12-27), so
the snapshot is 65 days (about 9 weeks) into the migration
window: main dead-version entries split 120 target max
factorio_version 2.0 (possible migration lag) vs 122 max <=1.1
(predating the 2.0 generation), proven and frozen alike.
Not all mods, not ecosystem prevalence. See RESULTS_SUMMARY.md,
TAXONOMY_AUDIT.md, paper/paper.tex. Verify: `python3
scripts/verify.py`; tests: `python3 -m unittest discover -s tests`.
