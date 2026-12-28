# P176 taxonomy audit

Universe: 26,588 portal internal names + frozen builtins
{base, core, quality, space-age, elevated-rails}. No virtual
provides exist in Factorio dependency syntax; no alternative
registry serves portal internal names; manual zip installs are
local pins outside the estimand. Deprecated portal mods still
count present (31 main entries target deprecated mods).

Corrections found in audit:
- `recycler` is a sixth official builtin, split from `quality`
  in 2.1.7 (Factorio wiki Recycler page, read 2026-12-27:
  "when the recycler mod (or, before version 2.1.7, the quality
  mod) is used..."). Frozen universe missed it: 8 main absent
  entries. Two carry version constraints (`>= 2.1.23`,
  `>= 2.1.24`); builtin version is assumed to track the game
  version, disclosed. Recycler-only: main F 92 -> 90.
- Case variants: absent `Tarantulator` (pilot), `krastorio2`,
  `krastorio2-spaced-out` (main) match portal `tarantulator`
  (latest 2.1.19, factorio_version 2.1), `Krastorio2` (2.1.4,
  2.1), `Krastorio2-spaced-out` (latest release 2.0.19 with
  factorio_version 2.1) in the frozen list snapshot. `MEGA`
  matches `mega` whose latest is 0.0.4 / factorio_version 1.0,
  so it stays dead-version. Whether the game resolves mod names
  case-insensitively is unverified; case-only sensitivity main
  F 92 -> 91, pilot 14 -> 13. Combined corrected main 89/240,
  pilot 13/36.
- Incompatibility-only F (pilot 6, main 39 frozen) is often
  predecessor-guard migration semantics (`foo-21 ! foo`), not
  rot. The conservative headline is optional/hidden-dead:
  frozen 53/240, corrected 50/240 (20.8%).
- Mechanism wording: dead means cannot activate / cannot fire
  against a portal install in 2.1. Against a locally installed
  old zip an incompatibility entry still fires, and an optional
  entry with an unsatisfied version constraint disables the
  declarant (wiki Tutorial:Mod structure, read 2026-12-27).
  No "never triggers" claim is made.
- Entry mix main: `?` 673, `(?)` 503, `!` 177; dead by prefix:
  `?` 89, `(?)` 100, `!` 82 (frozen). Absent main targets are
  22 distinct names, recycler 8 entries, rest singletons.
- Clustering: main F spans 76 owners; largest owner
  enragedbaldrick contributes 12/92 F units. Rates are unit
  rates over the frozen frame, not owner rates.
- Self-entries excluded; hard/`~` entries ignored for
  eligibility and F per protocol; unparseable entries would be
  U (none occurred: U 0/36 and 0/240).
