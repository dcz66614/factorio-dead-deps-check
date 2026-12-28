# P176 novelty

New mechanism vs P120-P175 (task list checked): no prior pilot measured
Factorio mod-portal optional/hidden/incompatibility dependency entries, nor
dead-by-game-version optional integrations in any ecosystem. Distinct from
P175 AUR Conflicts absent names (different registry/field; here present-but-
2.0-incompatible targets also count, with absent-only sensitivity), P108
JetBrains own until-build cap (own cap vs dependency target compatibility),
P095 HACS requirements vs HA constraints, P097 Tranco well-known files.
Disclosure: P175 protocol v1 considered Factorio and abandoned it BEFORE
any outcome because the list API lacks dependencies; P176 solves access by
hash-order per-mod fetch and measures it for the first time.
Concrete unmet need: after a Factorio major update, mod authors have no
portal signal that an optional integration target never got a compatible
release; the mod loads green and the integration silently never activates.
A runnable checker over the portal snapshot is the deliverable shape.
Taxonomy audit: universe = portal names + 5 builtins (base/core/quality/
space-age/elevated-rails); no virtual provides in Factorio dependency
syntax; no alternative registry for internal names; local zip pins excluded
by estimand and disclosed; deprecated != absent; incompatibility version
ignored per wiki; self-entries excluded.
