"""Tests for the op diff module (op_diff.py).

Compares the canonical original vs remount replays, plus hand-built edge cases
for verdicts and unmatched objectives. Real computation, no mocks.
"""

from __future__ import annotations

import pytest

from never_say_never_again.mission_replay import (
    LEGACY_SCENARIO,
    REMOUNT_CONFIG,
    ObjectiveSpec,
    RemountConfig,
    ReplayEngine,
    Scenario,
)
from never_say_never_again.op_diff import (
    OBJECTIVE_DIFF_ORDER,
    ObjectiveDiff,
    OpDiff,
    diff_outcomes,
)

TOL = 1e-9


@pytest.fixture(scope="module")
def canonical_diff() -> OpDiff:
    engine = ReplayEngine()
    identity = RemountConfig(intel_bonus=0.0, doctrine=1.0, realism_ceiling=1.0)
    original = engine.replay(LEGACY_SCENARIO, identity)
    remount = engine.replay(LEGACY_SCENARIO, REMOUNT_CONFIG)
    return diff_outcomes(original, remount)


def test_canonical_overall_verdict(canonical_diff: OpDiff):
    assert canonical_diff.overall == "improved"
    assert canonical_diff.weighted_delta > 0.0
    assert canonical_diff.only_original == ()
    assert canonical_diff.only_remount == ()
    assert canonical_diff.mismatched is False


def test_canonical_per_objective_improvement(canonical_diff: OpDiff):
    assert len(canonical_diff.diffs) == len(LEGACY_SCENARIO.objectives)
    assert canonical_diff.improved == len(LEGACY_SCENARIO.objectives)
    assert canonical_diff.regressed == 0
    assert canonical_diff.unchanged == 0
    for diff in canonical_diff.diffs:
        assert isinstance(diff, ObjectiveDiff)
        assert diff.verdict == "improved"
        assert diff.remount_score > diff.original_score


def test_objective_diff_order_is_constant():
    assert OBJECTIVE_DIFF_ORDER == ("improved", "regressed", "unchanged")


def test_identical_replays_produce_no_change():
    engine = ReplayEngine()
    config = RemountConfig(intel_bonus=0.0, doctrine=1.0, realism_ceiling=1.0)
    a = engine.replay(LEGACY_SCENARIO, config)
    b = engine.replay(LEGACY_SCENARIO, config)
    diff = diff_outcomes(a, b)
    assert diff.overall == "unchanged"
    assert diff.unchanged == len(LEGACY_SCENARIO.objectives)
    assert abs(diff.weighted_delta) < TOL


def test_regression_verdict_when_remount_hurts():
    engine = ReplayEngine()
    # A stunningly bad remount: everyone's intel drops to baseline 0.
    bad = Scenario(
        name="degraded",
        objectives=(
            ObjectiveSpec(
                objective_id="a", weight=1.0, difficulty=0.5, baseline_intel=0.9
            ),
            ObjectiveSpec(
                objective_id="b", weight=1.0, difficulty=0.5, baseline_intel=0.9
            ),
        ),
    )
    good_original = engine.replay(
        bad, RemountConfig(intel_bonus=0.0, doctrine=1.0, realism_ceiling=1.0)
    )
    # A regressive remount that somehow lowers effective intel below baseline.
    low_ceiling = RemountConfig(intel_bonus=0.0, doctrine=1.0, realism_ceiling=0.1)
    worse_remount = engine.replay(bad, low_ceiling)
    diff = diff_outcomes(good_original, worse_remount)
    assert diff.overall == "regressed"
    assert diff.regressed >= 1


def test_unmatched_remount_objective_skipped():
    engine = ReplayEngine()
    original = Scenario(
        name="o",
        objectives=(
            ObjectiveSpec(
                objective_id="keep", weight=1.0, difficulty=0.5, baseline_intel=0.8
            ),
        ),
    )
    remount = Scenario(
        name="o",
        objectives=(
            ObjectiveSpec(
                objective_id="keep", weight=1.0, difficulty=0.5, baseline_intel=0.8
            ),
            ObjectiveSpec(
                objective_id="new-only", weight=1.0, difficulty=0.5, baseline_intel=0.8
            ),
        ),
    )
    diff = diff_outcomes(
        engine.replay(original, RemountConfig(intel_bonus=0.0)),
        engine.replay(remount, RemountConfig(intel_bonus=0.0)),
    )
    # Only the shared objective is diffed.
    assert [d.objective_id for d in diff.diffs] == ["keep"]
    assert diff.unchanged == 1


def test_diff_requires_replay_results():
    with pytest.raises(ValueError):
        diff_outcomes("not-a-result", "not-a-result")  # type: ignore[arg-type]


def test_mean_delta_matches_computation():
    engine = ReplayEngine()
    identity = RemountConfig(intel_bonus=0.0, doctrine=1.0, realism_ceiling=1.0)
    original = engine.replay(LEGACY_SCENARIO, identity)
    remount = engine.replay(LEGACY_SCENARIO, REMOUNT_CONFIG)
    diff = diff_outcomes(original, remount)
    expected_mean = sum(d.delta for d in diff.diffs) / len(diff.diffs)
    assert abs(diff.mean_delta - expected_mean) < TOL
    # The weight-weighted delta differs from the unweighted mean because the
    # objectives are weighted unequally.
    assert abs(diff.weighted_delta - diff.mean_delta) > 1e-4


def test_custom_epsilon_reclassifies_tiny_deltas_as_unchanged():
    engine = ReplayEngine()
    scenario = Scenario(
        name="tiny",
        objectives=(
            ObjectiveSpec(
                objective_id="t", weight=1.0, difficulty=0.5, baseline_intel=0.51
            ),
            ObjectiveSpec(
                objective_id="u", weight=1.0, difficulty=0.5, baseline_intel=0.50
            ),
        ),
    )
    a = engine.replay(scenario, RemountConfig(intel_bonus=0.0))
    b = engine.replay(scenario, RemountConfig(intel_bonus=0.0))
    # A tiny epsilon keeps both unchanged; a huge epsilon also forces unchanged.
    strict = diff_outcomes(a, b, epsilon=1e-12)
    assert strict.unchanged == 2
    loose = diff_outcomes(a, b, epsilon=1.0)
    assert loose.overall == "unchanged"
    assert all(d.verdict == "unchanged" for d in loose.diffs)


def test_objective_present_on_only_one_side_is_skipped_entirely():
    """Unmatched objectives are surfaced on the diff rather than silently lost.

    The intersection is still what is diffed and aggregated, but the missing
    ids are now reported in ``only_original`` / ``only_remount`` so a caller
    can detect an objective-set mismatch.
    """
    engine = ReplayEngine()
    shared = ObjectiveSpec(
        objective_id="shared", weight=1.0, difficulty=0.5, baseline_intel=0.5
    )
    dropped = ObjectiveSpec(
        objective_id="dropped", weight=9.0, difficulty=0.9, baseline_intel=0.1
    )
    identity = RemountConfig(intel_bonus=0.0)

    two = Scenario(name="TWO", objectives=(shared, dropped))
    one = Scenario(name="ONE", objectives=(shared,))

    original = engine.replay(two, identity)
    remount = engine.replay(one, RemountConfig(intel_bonus=0.2))

    diff = diff_outcomes(original, remount)

    assert [d.objective_id for d in diff.diffs] == ["shared"]
    assert diff.improved + diff.regressed + diff.unchanged == 1
    assert diff.only_original == ("dropped",)
    assert diff.only_remount == ()
    assert diff.mismatched is True
    # The dropped objective carried weight 9.0; had it leaked into the
    # aggregate it would have dominated. Unity weights make the two averages
    # coincide for the single surviving objective.
    assert diff.weighted_delta == pytest.approx(diff.mean_delta, abs=TOL)


def test_unmatched_remount_objectives_are_reported_in_remount_order():
    engine = ReplayEngine()
    shared = ObjectiveSpec(
        objective_id="shared", weight=1.0, difficulty=0.5, baseline_intel=0.5
    )
    added_a = ObjectiveSpec(
        objective_id="added-a", weight=1.0, difficulty=0.5, baseline_intel=0.5
    )
    added_b = ObjectiveSpec(
        objective_id="added-b", weight=1.0, difficulty=0.5, baseline_intel=0.5
    )
    base = Scenario(name="BASE", objectives=(shared,))
    extended = Scenario(name="EXTENDED", objectives=(shared, added_a, added_b))

    diff = diff_outcomes(
        engine.replay(base, RemountConfig(intel_bonus=0.0)),
        engine.replay(extended, RemountConfig(intel_bonus=0.0)),
    )

    assert [d.objective_id for d in diff.diffs] == ["shared"]
    assert diff.only_original == ()
    assert diff.only_remount == ("added-a", "added-b")
    assert diff.mismatched is True


def test_scenario_weights_override_scenario_name():
    """A same-named scenario with custom weights is weighted by those weights."""
    engine = ReplayEngine()
    custom = Scenario(
        name="THUNDERBALL-65",
        objectives=(
            ObjectiveSpec(
                objective_id="recover_weapons",
                weight=100.0,
                difficulty=0.5,
                baseline_intel=0.8,
            ),
            ObjectiveSpec(
                objective_id="neutralize_cell",
                weight=1.0,
                difficulty=0.9,
                baseline_intel=0.1,
            ),
        ),
    )
    original = engine.replay(custom, RemountConfig(intel_bonus=0.0))
    remount = engine.replay(custom, RemountConfig(intel_bonus=0.15))

    diff = diff_outcomes(original, remount, scenario=custom)

    expected = (100.0 * diff.diffs[0].delta + 1.0 * diff.diffs[1].delta) / 101.0
    canonical = (0.35 * diff.diffs[0].delta + 0.30 * diff.diffs[1].delta) / 0.65
    assert diff.weighted_delta == pytest.approx(expected, abs=TOL)
    assert abs(diff.weighted_delta - canonical) > 1e-4


def test_scenario_weights_for_unknown_scenario_are_not_unity():
    """An unknown-name scenario keeps its own weights when the scenario is passed."""
    engine = ReplayEngine()
    scenario = Scenario(
        name="NOT-A-CANONICAL-SCENARIO",
        objectives=(
            ObjectiveSpec(
                objective_id="a", weight=1.0, difficulty=0.4, baseline_intel=0.5
            ),
            ObjectiveSpec(
                objective_id="b", weight=99.0, difficulty=0.6, baseline_intel=0.3
            ),
        ),
    )
    original = engine.replay(scenario, RemountConfig(intel_bonus=0.0))
    remount = engine.replay(scenario, RemountConfig(intel_bonus=0.25))

    diff = diff_outcomes(original, remount, scenario=scenario)

    expected = (diff.diffs[0].delta + 99.0 * diff.diffs[1].delta) / 100.0
    assert diff.weighted_delta == pytest.approx(expected, abs=TOL)
    assert diff.weighted_delta != pytest.approx(diff.mean_delta, abs=1e-4)


def test_unknown_scenario_falls_back_to_unity_weights():
    """A scenario the package does not ship gets unity weights, not a crash."""
    engine = ReplayEngine()
    scenario = Scenario(
        name="NOT-A-CANONICAL-SCENARIO",
        objectives=(
            ObjectiveSpec(
                objective_id="a", weight=1.0, difficulty=0.4, baseline_intel=0.5
            ),
            ObjectiveSpec(
                objective_id="b", weight=99.0, difficulty=0.6, baseline_intel=0.3
            ),
        ),
    )
    original = engine.replay(scenario, RemountConfig(intel_bonus=0.0))
    remount = engine.replay(scenario, RemountConfig(intel_bonus=0.25))

    diff = diff_outcomes(original, remount)

    # Under unity weights the weighted mean collapses onto the plain mean even
    # though the scenario's own weights differ by a factor of 99.
    assert diff.weighted_delta == pytest.approx(diff.mean_delta, abs=TOL)
    assert diff.overall == "improved"


def test_negative_epsilon_is_rejected():
    """A negative epsilon would silently invert every verdict.

    The verdict test is ``delta > epsilon`` (improved) / ``delta < -epsilon``
    (regressed), so a negative epsilon makes even a zero delta classify as
    improved — an identical remount would report itself improved. epsilon is a
    threshold, so it must be a finite non-negative number.
    """
    engine = ReplayEngine()
    identity = RemountConfig(intel_bonus=0.0, doctrine=1.0, realism_ceiling=1.0)
    original = engine.replay(LEGACY_SCENARIO, identity)
    remount = engine.replay(LEGACY_SCENARIO, REMOUNT_CONFIG)
    for bad in (-1.0, 0.0 - 1e-12, float("nan"), float("inf"), -float("inf")):
        with pytest.raises(ValueError, match="epsilon"):
            diff_outcomes(original, remount, epsilon=bad)
    # A valid non-negative epsilon still works.
    assert diff_outcomes(original, remount, epsilon=0.0).overall == "improved"
