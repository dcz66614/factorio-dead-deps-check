# P176 taxonomy audit

Universe: 26,588 portal internal names + frozen builtins
{base, core, quality, space-age, elevated-rails} = 26,589,
because base/quality/space-age/elevated-rails are also portal
names and only `core` is new; proven universe adds `recycler`
for 26,590. No virtual provides exist in Factorio dependency
syntax; no alternative registry serves portal internal names;
off-portal / locally patched 2.1 zip installs are local pins
outside the estimand. Deprecated portal mods still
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
  so it stays dead-version (latest 0.0.4/factorio_version 1.0,
  released 2020-09-06; verify.py supplements releases["mega"]
  from the frozen list, as for tarantulator, and asserts
  unknown_entries == 0; corrected dead entries 261, of which
  243 dead-version). Whether the game resolves mod names
  case-insensitively is unverified; case-only sensitivity main
  F 92 -> 91, pilot 14 -> 13. Combined (proven recycler + unverified case) main 89/240,
  pilot 13/36; proven recycler-only main 90/240 (optional
  51/240), pilot 14/36 (optional 8/36) is the headline.
- Incompatibility-only F (pilot 6, main 39 frozen and corrected;
  main split 38 present-but-old target, 1 absent) is often
  predecessor-guard migration semantics (`foo-21 ! foo`), not
  rot. The proven headline is optional/hidden-dead:
  frozen 53/240, recycler-corrected 51/240 (21.3%), reported
  first; 50/240 adds unverified case resolution.
- `+` recommended dependency prefix exists in the Factorio
  2.1.7 mod-structure docs (lua-api.factorio.com, read
  2026-12-27) and was not in the frozen protocol. It is outside
  the mechanism/estimand: `+`-only declarants were not eligible
  and their count is unknown from stored units (non-supported
  entries were not stored). The CLI parses `+` separately and
  never counts it F.
- Mechanism wording: dead means cannot activate / cannot fire
  against a portal install in 2.1. Against an off-portal copy
  (e.g. a locally patched 2.1 zip) present in the mods folder an
  incompatibility entry still fires, and an optional entry with
  an unsatisfied version constraint disables the declarant
  (wiki Tutorial:Mod structure, read 2026-12-27).
  No "never triggers" claim is made.
- Entry mix main: `?` 673, `(?)` 503, `!` 177; dead by prefix:
  `?` 89, `(?)` 100, `!` 82 (frozen). Absent main targets are
  22 distinct names, recycler 8 entries, rest singletons.
- Clustering: main spans 199 owners; frozen F spans 76 owners,
  proven F 74 (optional/hidden F 49), corrected F 73 (optional
  48); largest owner enragedbaldrick contributes 12 F units,
  all incompatibility-only, 0 optional/hidden. Excluding that
  owner: frozen 80/228 (optional 53/228), proven 78/228
  (optional 51/228, numerator unchanged), corrected 77/228
  (optional 50/228). Rates are unit rates over the frozen
  frame, not owner rates.
- Migration window: Factorio 2.1 stable 2026-10-23 (FFF-449,
  https://www.factorio.com/blog/post/fff-449, read 2026-12-27);
  snapshot 2026-12-27 is 65 days (about 9 weeks) later.
  Dead-version entries by maximum target factorio_version:
  main frozen/proven 242 = 120 max 2.0 (77 units, possible
  migration lag) + 122 max <=1.1 (35 units, predating 2.0);
  corrected 243 = 120 + 123. Pilot 22 = 16 + 6. Proven
  headline Wilson 95%: optional 51/240 [16.55%, 26.86%],
  all-prefix 90/240 [31.62%, 43.78%] (model-based reordering).
- Self-entries excluded; hard/`~` entries ignored for
  eligibility and F per protocol; unparseable entries would be
  U (none occurred: U 0/36 and 0/240).
