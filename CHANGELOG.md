# Changelog

All notable changes to this project are documented here.

## [Unreleased]

### Added

- Added public Sidecar metadata and tests for the repository name and
  empty lock. With the pinned protocol and development dependencies,
  `python -m pytest -q` passed, including both new metadata tests.

### Fixed

- Clarified that `optimal_campaign_length` returns the first replay count
  at which the campaign breaks even or loses value. The calculation is unchanged.

## [2026.12.29] (planned)

### Changed

- Use calendar versions for development. Retain the original citation and
  the December repository-standard milestone.
- Map the existing advisory profile and experiment plan to the Template
  schema. Document the figure and table identifiers and include source
  copies of the manuscript figures for readers of the repository.

## [0.1.0] - 2026-12-25

### Added
- Standardized docxology public-repository documentation, release metadata, tests/CI records and verification.
