# P176 results summary

Headline (proven recycler correction): optional/hidden 51/240 (21.3%); all-prefix 90/240; frozen protocol 92/240. Case-insensitive sensitivity (unverified): 50/240 optional, 89/240 all-prefix.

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

Proven correction (recycler as documented 6th builtin):
pilot F 14/36 (optional 8/36), main F 90/240 (37.5%), optional
51/240 (21.3%), absent-any 10/240, dead entries 263.
Unverified case-insensitive sensitivity on top: pilot F 13/36
(optional 7/36), main F 89/240 (37.1%, Wilson 31.22%-43.35%),
optional 50/240 (20.8%), absent-any 9/240, dead entries 260;
case-only main 91/240. GO unchanged under every correction.
Headline order: proven optional/hidden 51/240 first, proven
all-prefix 90/240, frozen protocol 92/240, case sensitivity last.
Incompatibility-only units are 39/240 (38 present-but-old
target, 1 absent) and are often predecessor-guard migration
semantics, not rot. Owner sensitivity: main spans 199 owners,
corrected F spans 73; excluding the largest owner (12 F units)
gives corrected 77/228 (frozen 80/228). The `+` recommended
prefix exists in the 2.1.7 docs and is outside the frozen
mechanism/estimand; `+`-only declarants were not eligible and
their count is unknown from stored units.

Estimand: eligible 2.1 declarants in the frozen snapshot only.
Local zip installs are outside it. No opencode/Codex/Gemini/
GitHub was used in pilot, main, or this establishment build;
deterministic scripts only.
