# Manuscript figure and table registry

The [experiment plan](../../../experiment_plan.yaml) uses the following
identifiers for the figures in the [results](../03_results.md).
Each link opens a source preview. The corresponding reader input has
the same filename under `output/figures/`.

| Figure ID | Source preview |
| --- | --- |
| `fig:op-diff-scores` | [op_diff_scores.png](../../figures/op_diff_scores.png) |
| `fig:asset-distribution` | [asset_distribution.png](../../figures/asset_distribution.png) |
| `fig:asset-allocation` | [asset_allocation.png](../../figures/asset_allocation.png) |
| `fig:learning-curve` | [learning_curve.png](../../figures/learning_curve.png) |
| `fig:sensitivity-sweep` | [sensitivity_sweep.png](../../figures/sensitivity_sweep.png) |

`tbl:command-score` identifies the first table under **Command score**
in the [results](../03_results.md#command-score). Its original and
remount columns and the delta come from the manuscript tokens.

## Provenance

The previews are byte copies of the figures generated from
[the source snapshot](https://github.com/docxology/bond-never_say_never_again/commit/2bf637d45cff570ea6ccb568a35ef16eef010cb6).
The figure code, parameters and data are unchanged in this metadata update.
The source previews resolve `../figures/` from `docs/manuscript/`. The full
reader resolves the same links from `output/manuscript/` after generation.

When figures or inputs change, run the [manuscript build](../AGENTS.md),
compare each generated PNG with the corresponding source preview, inspect
any differences and refresh the set together with this record. Never
hand-edit generated images. A source preview cannot establish that the
PDF or HTML reader passed validation.
