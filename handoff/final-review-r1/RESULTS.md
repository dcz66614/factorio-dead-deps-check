# P176 results summary

Frozen protocol (sha256 ba5b77b1..., frozen before classification;
v1 access amendment disclosed in PILOT_PROTOCOL.md): portal list
26,588 names (sha256 552d0fb0...), candidates latest
factorio_version 2.1: 8,483, hash-order walk 609 -> 276 eligible
declarants, pilot first 36, main next 240, no pooling.

Pilot frozen: F 14/36, N 22, U 0, conclusive 36/36, bounds
[14/36, 14/36]; 142 entries, 24 dead (2 absent, 22 dead-version);
optional/hidden F 8/36, absent-only 2/36, incompatibility-only
6/36. Controls 12/12, replay 6/6, gates pass -> GO.

Main frozen: F 92/240 (38.3%, Wilson 95% 32.41%-44.62%
model-based reordering uncertainty, frozen frame only), N 148,
U 0, conclusive 240/240, bounds [92/240, 92/240]; 1,353 entries,
271 dead (29 absent, 242 dead-version), 211 distinct dead
targets, F units span 76 owners (largest owner 12/92, disclosed
clustering). Optional/hidden F 53/240 (22.1%), absent-only
16/240, version-dead 88/240, incompatibility-only 39/240,
deprecated-target entries 31 (deprecated still counts present).

Corrected sensitivity (recycler as 6th builtin + unique
case-insensitive absent resolution): pilot F 13/36 (optional
7/36), main F 89/240 (37.1%, Wilson 31.22%-43.35%), optional
50/240 (20.8%), absent-only 9/240, dead entries 260.
Recycler-only main 90/240; case-only main 91/240. GO unchanged
under every correction. Headline reporting must carry the
corrected and optional-only figures alongside the frozen 92/240:
incompatibility-only units are often predecessor-guard migration
semantics, not rot.

Estimand: eligible 2.1 declarants in the frozen snapshot only.
Local zip installs are outside it. No opencode/Codex/Gemini/
GitHub was used in pilot, main, or this establishment build;
deterministic scripts only.
