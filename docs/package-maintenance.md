# Maintain the never_say_never_again package

The distribution at this revision is `never_say_never_again` 2026.12.29, with
Python compatibility `>=3.11`. This checkout selects Python 3.15 in [`.python-version`](../.python-version).
[Project metadata](../pyproject.toml) declares the package and compatibility.
[The lockfile](../uv.lock) records resolved dependency versions and sources.

## Dependency provenance

- `bond-api` resolves to a sibling checkout at `../bond-api`. The
  lockfile records the relative path. A different checkout at that
  path can supply different source bytes.

## Prepare the protocol for a standalone clone

From the root of a fresh clone with no existing `../bond-api` directory, obtain
the compatible 0.1.0 protocol snapshot carried by the public Quantum package.
The pinned revision fixes the bytes used for the local path dependency.

```sh
protocol_source="$(mktemp -d)"
git -C "$protocol_source" init -q
git -C "$protocol_source" fetch --depth 1 https://github.com/docxology/bond-quantum_of_solace.git 1e5d3b73312e8c991e7ef4adc814bf290dde04c4
git -C "$protocol_source" restore --source=FETCH_HEAD --worktree -- vendor/bond-api
mkdir ../bond-api && cp -R "$protocol_source/vendor/bond-api/." ../bond-api/
uv sync --locked --extra dev
uv run --no-sync python -c 'import bond_api'
```

The sibling directory contains the protocol package, its license and its
provenance record. An existing suite checkout can keep using its own sibling.

## Citation and release records

[Citation metadata](../CITATION.cff), [CodeMeta](../codemeta.json), and
[Zenodo metadata](../.zenodo.json) describe this package. Check the
version fields that are present against the project metadata. A repository
metadata file does not establish that a release has been deposited.

For a documentation review, run `git diff --check` and verify the relative
links added by the change against the tracked checkout. These checks
provide evidence about the documentation and package records.
