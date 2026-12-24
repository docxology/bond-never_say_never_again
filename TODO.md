# TODO — never_say_never_again (REMOUNT)

`never_say_never_again` is the PROJECT BOND film package for mission codename
**REMOUNT**: a pure, deterministic domain core (seven stdlib-only modules —
replay, op diff, asset migration, escalation risk, marginal-gain allocation,
replay learning, sensitivity) behind three adapters (`mission.py` implementing
the frozen `bond_api.MissionProvider`, `manuscript_variables.py`, `figures.py`).

Measured test counts and coverage are not repeated in this file. They live in
[`docs/_generated/COUNTS.md`](docs/_generated/COUNTS.md) and are regenerated
from a real run with `uv run python scripts/z_generate_counts.py`.

Items closed in earlier remediation passes (C1, C2, C3, V1, D1, and WF1, landed
in #17–#20) have been removed from the open list. What remains was re-checked
against the current tree and the current limitations in
[`docs/manuscript/07_scope_and_related_work.md`](docs/manuscript/07_scope_and_related_work.md).

## Open work

### Correctness and verification

| # | Item |
| --- | --- |
| C4 | **The canonical `MISSION_SEED` is inert but not visibly so.** `MISSION_SEED` is provenance-only: nothing samples, so changing it cannot change a result, and the config mirror pins the value. **Done when:** a test replays the canonical scenario under two different `MISSION_SEED` values (monkeypatching the module constant, the one permitted environment substitution per `docs/testing_philosophy.md`) and asserts identical `ReplayResult`s. **Demonstrate:** `uv run pytest tests/test_mission_replay.py -v`. |
| V2 | **The allocation-ceiling branch is not exercised by the canonical pool.** `_score_with` clamps at `1.0`, but every canonical objective's `base_score + improvement_cap` currently stays below it, so the clamp is reached only by synthetic-objective tests. **Done when:** a test explicitly asserts the invariant "no canonical objective's `base_score + improvement_cap` exceeds `1.0`", so a curve change that crosses the ceiling must be a deliberate, visible edit. **Demonstrate:** `uv run pytest tests/test_asset_allocator.py -v`. |
| V3 | **The uniform-spread comparator no longer discriminates.** `tests/test_asset_allocator.py` compares the greedy against a naive uniform spread, but on the replay-derived pool the two land on the same assignment; the discriminator is the exhaustive-optimality test with its unweighted negative control. **Done when:** the uniform comparator is evaluated on a pool where it differs (proving it can fail) or deleted as redundant. **Demonstrate:** `uv run pytest tests/test_asset_allocator.py -v`. |

### Documentation

| # | Item |
| --- | --- |
| D2 | **`scripts/AGENTS.md` row descriptions are unverified against their scripts.** Every row was audited by hand and `execute.py` was corrected, but no gate prevents future drift. **Done when:** a test reads each script's module docstring and asserts the `scripts/AGENTS.md` table row for that script is consistent with it. **Demonstrate:** `uv run pytest tests/test_scripts_smoke.py -v`. |

### Extension

Both items below are declared integration points against Layer 0
(`bond-utilities`). Neither should be worked around in-package.

| # | Item |
| --- | --- |
| E1 | **Provenance persistence should delegate to `bond-utilities`.** `mission.py` builds its `Provenance` block in-package. `bond_utilities.mission_io.record_provenance_outcome` ships the intended helper, but `pyproject.toml` declares only `bond-api`. **Watch out:** `record_provenance_outcome` defaults `started_at` to `datetime.now(timezone.utc)`, which would break the determinism invariant unless `started_at` is passed explicitly. **Done when:** `bond-utilities` is declared as a path dependency, `mission.py` delegates persistence while `Provenance.input_hash` keeps byte-identical semantics (pin the pre-change hash in a test first), and two consecutive `scripts/execute.py` runs produce byte-identical JSON. **Demonstrate:** `uv run pytest tests/ --cov=src --cov-fail-under=90` and two `scripts/execute.py` runs diffed. |
| E2 | **Signed asset chains — blocked upstream.** `legacy_assets.py` is fingerprint-only: it detects tampering against a declared SHA-256 digest but models no chain of custody and offers nothing against an attacker who rewrites content and digest together. No signing or integrity-registry helper exists in `bond-utilities` yet. **Done when:** `bond-utilities` ships a signed-chain / integrity-registry helper and a thin adapter layers it over `AssetCatalog` without changing the pure core's shape or its stdlib-only import list. **Demonstrate:** `uv run pytest tests/test_legacy_assets.py -v` plus the domain-purity test in `tests/test_mission_provider.py`. |

## Known limitations (not bugs)

Accepted, deliberate, and stated in the manuscript's own limitations section.

1. **The success model is illustrative, not calibrated.** A single logistic
   curve with a hand-chosen sensitivity; no claim is an empirical claim about
   real operations.
2. **All parameters are chosen, not fitted.** Detection rate, learning rate,
   allocation caps and efficiencies, reward, and penalty are stipulated inputs.
   The sensitivity analysis sweeps one parameter at a time (OAT), not the joint
   space.
3. **The migration is fingerprint-only.** It detects tampering against a
   declared digest but models no signatures or chain of custody (see E2).
4. **An unscanned asset is treated as self-consistent.** Absence of a
   fingerprint is not evidence of integrity.
5. **`MISSION_SEED` is provenance-only.** Nothing samples, so the seed cannot
   change a result. It is mirrored into `docs/manuscript/config.yaml` and
   gate-checked so provenance records agree.
6. **`wall_time_s` is fixed at `0.0`.** Read it as "not recorded", not
   "instantaneous" — a wall-clock read would break determinism.
7. **Coverage is a floor, not evidence.** See the caveat in
   [`docs/_generated/COUNTS.md`](docs/_generated/COUNTS.md).
8. **The uniform-spread comparator currently proves only a floor** (see V3).
   The discriminating gate is the exhaustive-optimality search with its
   unweighted-selection negative control.
9. **Scope is exactly this directory.** The canonical upstream is the public
   GitHub repository `docxology/bond-never_say_never_again`; publish through a
   reviewed pull request, never by an ad-hoc push.

## Guardrails to preserve

Invariants, not tasks. Any change above must keep all of these true.

1. The domain core stays `bond_api`- and `infrastructure`-free and stdlib-only
   (seven modules: `mission_replay.py`, `op_diff.py`, `legacy_assets.py`,
   `remount_risk.py`, `asset_allocator.py`, `learning_curve.py`,
   `sensitivity.py` — enforced by the AST-based purity gate in
   `tests/test_mission_provider.py`).
2. No mock framework. Real data, real computation; `monkeypatch` for
   environment isolation only.
3. Manuscript metrics stay `{{TOKEN}}`-injected, never hand-authored in prose.
4. Deterministic: no RNG, no wall-clock in persisted artifacts, no network.
5. `mission.py`'s public shape is frozen: `GADGET_REGISTRY`, `MissionProvider`,
   `film`, and the five protocol methods `brief`/`recon`/`plan`/`execute`/
   `debrief`. Adding a module-level name is safe; renaming or removing one
   breaks the fleet.
6. One canonical source per constant; `docs/manuscript/config.yaml` mirrors them
   and the mirror is gate-checked by `assert_config_mirrors_the_code_constants`.

## Verification

Run from this directory. Read the output of each — an exit code alone is not
evidence. If `uv` reports `Failed to initialize cache`, that is a sandbox
restriction; rerun with the sandbox disabled.

```bash
uv sync --extra dev

uv run pytest tests/ --cov=src --cov-fail-under=90
# Live test count and coverage: docs/_generated/COUNTS.md
# On an external volume, point coverage at a local disk first
# (COVERAGE_FILE=/tmp/.coverage) — its SQLite store fails on some non-local FS.

uv run ruff check src/ scripts/ tests/
uv run ruff format --check src/ scripts/ tests/
uv run mypy src/ scripts/

uv run python scripts/00_preflight.py           # protocol conformance
uv run python scripts/run_mission.py            # full five-stage flow
uv run python scripts/z_generate_manuscript_variables.py

rg -n "template[_]code_project" . --glob '!uv.lock' --glob '!.git/**'  # expect zero
git status --short   # expect clean — output/ is git-ignored
```
