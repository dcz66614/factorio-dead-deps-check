# P176 novelty and related work

No prior P120-P175 pilot measured Factorio mod-portal
optional/hidden/incompatibility dependency entries, nor
dead-by-game-version optional integrations in any ecosystem.
Distinct from P175 AUR Conflicts absent names (different
registry/field; here present-but-no-2.1-release targets also
count, with absent-any sensitivity), P146 AUR optdepends,
P108 JetBrains own until-build cap, P095 HACS requirements.
Disclosure: P175 protocol v1 considered Factorio and abandoned
it before any outcome because the list API lacks dependencies;
P176 solves access by hash-order per-mod `/full` fetch.

Related work (read 2026-12-27):
- Factorio wiki, Tutorial:Mod structure
  (https://wiki.factorio.com/index.php?title=Tutorial%3AMod_structure&direction=next&oldid=193975):
  dependency prefixes `!` incompatibility, `?` optional, `(?)`
  hidden optional, `~` load-order-free, none = hard;
  incompatibility ignores version; optional with unsatisfied
  version disables the declarant.
- Factorio wiki, Mod portal API
  (https://wiki.factorio.com/index.php?title=Mod_portal_API&direction=next&oldid=195197):
  `/api/mods`, `/api/mods/{name}/full`; only the full endpoint
  includes dependencies in info_json.
- Factorio lua-api 2.1.7, Mod Structure
  (https://lua-api.factorio.com/2.1.7/auxiliary/mod-structure.html,
  read 2026-12-27): prefixes include `+` recommended, which the
  frozen protocol did not cover; disclosed as outside the
  estimand in TAXONOMY_AUDIT.md.
- Factorio Friday Facts #449, 2.1 Stable
  (https://www.factorio.com/blog/post/fff-449, posted
  2026-10-23, read 2026-12-27): 2.1 marked stable; the
  2026-12-27 snapshot is about 9 weeks into the migration
  window, hence the dead-version max-factorio_version strata.
- Factorio wiki, Recycler
  (https://wiki.factorio.com/index.php?title=Recycler&oldid=221329):
  recycler mod split from quality before/after 2.1.7.
Off-portal / locally patched 2.1 zip installs are outside the
estimand. The portal itself gives authors no signal that an optional
integration target never got a 2.1-compatible release; the
checker over a supplied snapshot is the deliverable.
