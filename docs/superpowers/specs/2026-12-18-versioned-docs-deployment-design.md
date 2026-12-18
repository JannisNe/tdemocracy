# Versioned Documentation Deployment

## Goal

Publish documentation at:

- `/tdemocracy/latest/` from every successful documentation build on `main`
- `/tdemocracy/v<version>/` for each published release, such as `/tdemocracy/v0.0.8/`

Previously, the Pages workflow deployed one artifact at the site root, so each deployment replaced all prior documentation.

## Design

Extend the existing documentation workflow to run for both `main` pushes and published releases. The workflow will:

1. Build the documentation from the checked-out revision.
2. Select `latest` for a `main` push or the release tag name for a published release.
3. Fetch the persistent `gh-pages` branch.
4. Replace only the selected directory in that branch.
5. Upload the complete merged branch contents as the Pages artifact.
6. Deploy the artifact with the existing GitHub Pages deployment action.

The workflow will push the updated site tree back to `gh-pages`, allowing later runs to preserve previously published versions. A concurrency group will serialize docs deployments so simultaneous `main` and release events cannot overwrite one another.

The release/PyPI workflow remains separate and unchanged. Release documentation uses the release event's tag checkout, so its generated API documentation matches the released source.

## Version and path rules

- `main` pushes write to `latest/`.
- Published release events write to the exact tag name, expected to be `v<version>`.
- Only the selected directory is deleted before copying new output.
- Existing version directories are retained indefinitely.
- Sphinx output is copied without changing links; its relative assets work from either nested path.

## Failure handling

- Documentation build failures prevent any Pages branch update.
- A failed or conflicting branch update fails the workflow rather than silently deploying an incomplete tree.
- Concurrent deployments are queued by the workflow concurrency group.

## Validation

- Validate the workflow YAML and inspect the resulting changed paths.
- Run the existing local documentation build with `make docs`.
- Confirm the workflow updates `latest/` and release-version directories without deleting other directories by exercising the merge shell logic locally where practical.
