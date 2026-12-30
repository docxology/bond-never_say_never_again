# Versioning and releases

The development version is `2026.12.29`. Use `YYYY.MM.DD` for new development
and add `.N` for later revisions on the same day. Align `pyproject.toml`, the
editable distribution in `uv.lock`, the package `__version__`, `CITATION.cff`,
CodeMeta, Zenodo, the manuscript configuration and example, the overview,
the API index and the newest numbered changelog entry. Mark drafts as
`unreleased` in the configuration and `(planned)` in the changelog. Cite
a development snapshot by commit.

The [original 0.1.0 source](https://github.com/docxology/bond-never_say_never_again/commit/8000a04a326d49237613280008322aac054b6593)
and software citation date to August 4, 2026. The manuscript recorded
August 5, 2026. The [December 25 entry](../releases/v0.1.0.md) records the
repository-standard update. Keep those historical dates distinct.

The [protocol dependency](../package-maintenance.md) and the BOND layer
contract retain their independent versions. A new draft does not change
the protocol, the publication series or the deposit access setting.

Before release: regenerate derived docs, run tests, add release notes under
`docs/releases/`, and tag only with maintainer authorization. Never move or
delete tags or minted DOIs.
