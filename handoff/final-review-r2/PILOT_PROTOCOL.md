# P176 pilot protocol v2 (frozen before any classification outcome)
Amendment disclosure: v1 (sha256 67fe998b…) targeted factorio_version 2.0
via the plain per-mod endpoint and collected 0 eligible in 448 walked
before being stopped. Inspection of API shape only (no unit classified, no
F/N/U seen) showed: current portal factorio_version is 2.1 (8,483 mods;
2.0: 6,329), dependencies appear only in /full releases info_json, and 162
legacy internal names contain spaces. v2 fixes access/version/parse only;
mechanism, gates, hash seed unchanged.

Mechanism: Factorio mod-portal declarant whose latest release targets
factorio_version "2.1" and declares >=1 optional (`?`), hidden-optional
(`(?)`) or incompatibility (`!`) dependency entry that is DEAD in the frozen
snapshot: target internal name absent from the portal name universe and not
a builtin, OR target present but no portal release of the target has
info_json.factorio_version == "2.1" satisfying the entry version constraint
(incompatibility ignores version, per Factorio wiki). The game loads the
declarant green; the optional integration can never activate in 2.1 / the
incompatibility guard can never fire against a portal install. Locally
installed old zips are outside the estimand (disclosed, cf. P175).

Resolution universe (pre-enumerated): all internal names in the frozen
mods.factorio.com/api/mods?page_size=max list snapshot, plus builtins
{base, core, quality, space-age, elevated-rails} (treated as present with a
2.1-compatible release). No alternative registry exists for portal internal
names; manual zip installs are local pins, excluded by estimand. Deprecated
portal mods still count present (still downloadable/enableable).

Frame/sampling: candidates = list-snapshot mods whose latest_release
info_json.factorio_version == "2.1"; hash-order by sha256("p176:"+name);
walk fetching /api/mods/{quoted name}/full until 276 eligible declarants
collected or 3,000 candidates walked or frame exhausted. Eligible: latest
release (matched by list-snapshot version, fallback max released_at) has
>=1 supported optional/hidden/incompatibility entry with target != self.
Supported entry parse: optional prefix (?)/(?)/!/~, then target name
(legacy names may contain spaces; name = text up to a version operator
<,<=,=,>=,> followed by a dotted version, trimmed), optional constraint.
Hard entries (no prefix or `~`) ignored for eligibility and F.
Pilot = first 36 eligible; main = next 240 (only if pilot GO; no pooling).
Additional pool gate: 240 further eligible collected in the same walk.
If <276 eligible within the walk cap, pool is infeasible: report and stop.

Classification per unit: F if >=1 dead supported entry; N if all supported
entries live; U if no F and (any entry unparseable, target fetch failed after
one retry, or target release factorio_version missing on all releases).
Target releases from /api/mods/{target}/full, cached.
Bounds [F/36, (F+U)/36]. Sensitivity (reported, taxonomy audit):
absent-only F; optional/hidden-only F (excl. incompatibility-only units);
present-but-incompatible-version F; deprecated-target entries.

Gates: F>=3/36, conclusive (F+N)>=33/36, additional>=240, controls 12/12
synthetic classifier cases, replay 6/6 (refetch 6 pilot units + targets,
classification and entry list identical).
Estimand: eligible declarants in the frozen snapshot only, not all mods,
not ecosystem prevalence. No GitHub, no Gemini, no Codex, no opencode.
Deterministic scripts only. 429 = hard stop.
