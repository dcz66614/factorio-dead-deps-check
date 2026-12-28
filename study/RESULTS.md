# P176 Factorio dead optional/incompatibility dependencies — pilot GO, main done

Mechanism: Factorio 2.1 declarant (latest release factorio_version 2.1)
with >=1 optional `?` / hidden-optional `(?)` / incompatibility `!` entry
that is dead in the frozen portal snapshot: target absent from portal names
+ builtins, or present with no 2.1-compatible release satisfying the
constraint. Optional integration silently never activates; incompatibility
guard silently never fires against a portal install. Local zip pins are
outside the estimand.

Protocol v2 sha256 ba5b77b1… frozen before classification (v1 2.0/plain-
endpoint access failure, 0 eligible, amended pre-outcome; see protocol).
Snapshot: portal list 26,588 names sha256 552d0fb0…; candidates with latest
fv 2.1: 8,483; hash-order walk 609 candidates -> 276 eligible declarants
(pilot 36 + additional 240). Universe 26,589 (portal + builtins).

Pilot: F 14/36, N 22, U 0, conclusive 36/36, bounds [14/36, 14/36];
142 entries, 24 dead (2 absent, 22 dead-version). Sensitivity:
optional/hidden-dead F 8/36, absent-only F 2/36, version-dead F 12/36.
Controls 12/12, replay 6/6. Gates all pass -> GO.
Main next 240 (no pooling): F 92/240 (38.3%), N 148, U 0, conclusive
240/240, bounds [92/240, 92/240]; 1,353 entries, 271 dead (29 absent,
242 dead-version). Sensitivity: optional F 53/240 (22.1%), absent-only
16/240, version-dead 88/240.

Taxonomy audit (honest corrections):
- `recycler` is a 6th 2.1 builtin (split from quality in 2.1.7), missed
  in the frozen universe: 8 main absent entries. Case-insensitive absent
  matches tarantulator / Krastorio2 / Krastorio2-spaced-out have 2.1
  releases (game case-sensitivity unverified); mega does not.
  Recycler+case-corrected: pilot F 13/36 (optional 7/36), main F 89/240
  (optional 50/240). GO unchanged under every correction.
- Incompatibility-only F (pilot 6, main 39) is often predecessor-guard
  migration semantics (`foo-21 ! foo`), not rot; headline keeps the frozen
  definition, optional-dead sensitivity is the conservative figure.
- Deprecated targets still count present (pilot 4, main 31 entries).

Estimand: eligible 2.1 declarants in the frozen snapshot only.
Routes: deterministic scripts only. No opencode call was ever made (route
change complied, nothing to retry); no Codex, Gemini, or GitHub.
Establishment/Gemini/GitHub not done (pilot task); ready for establishment
with recycler added to the builtin universe.
