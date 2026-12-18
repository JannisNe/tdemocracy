# Versioned Documentation Deployment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish `main` documentation at `latest/` and preserve each published release at its `v<version>/` path on GitHub Pages.

**Architecture:** Extend the existing docs workflow to build on `main` pushes and published releases. The workflow will merge the generated HTML into a persistent `gh-pages` branch, replacing only the selected directory, then deploy the complete branch tree with the existing Pages actions.

**Tech Stack:** GitHub Actions, Bash, Sphinx, `actions/upload-artifact`, `actions/upload-pages-artifact`, `actions/deploy-pages`.

**Spec:** `docs/superpowers/specs/2026-12-18-versioned-docs-deployment-design.md`

## Global Constraints

- `main` pushes write to `/tdemocracy/latest/`.
- Published release events write to the exact release tag path, expected to be `/tdemocracy/v<version>/`.
- Existing version directories are retained indefinitely.
- The release/PyPI workflow remains separate and unchanged.
- No new runtime or workflow dependency is required.

## Review Focus

- A first deployment when `gh-pages` does not exist must create the branch instead of failing.
- A later `main` build must replace only `latest/`, preserving all release directories.
- A later release build must replace only its own `v<version>/`, preserving `latest/` and other releases.
- A malformed release tag must not become an unsafe filesystem path.
- Two docs events must serialize rather than race while updating `gh-pages`.

---

### Task 1: Merge and deploy versioned documentation

**Files:**

- Modify: `.github/workflows/deploy-docs.yml`

**Interfaces:**

- Consumes: the existing `make docs` output at `docs/_build/html`; `github.event_name`, `github.ref`, and `github.event.release.tag_name`.
- Produces: a `gh-pages` branch containing `latest/` and version directories, plus a GitHub Pages deployment of that complete tree.

- [ ] **Step 1: Update workflow triggers and concurrency**

Add the `release: types: [published]` trigger alongside the existing `main` push and pull-request triggers. Add a repository-wide docs concurrency group with `cancel-in-progress: false` so queued runs preserve both updates.

- [ ] **Step 2: Preserve the existing documentation build and transfer its output**

Keep the current checkout, Poetry environment, Graphviz setup, dependency installation, and `make docs` steps. Replace the build job's Pages-artifact upload with `actions/upload-artifact@v5`, naming the artifact `docs-html` and uploading `docs/_build/html`.

- [ ] **Step 3: Merge the build into `gh-pages`**

In the deploy job, retain Pages and contents write permissions, download `docs-html`, and update the branch with a quoted Bash script:

```bash
if [[ "$GITHUB_EVENT_NAME" == "release" ]]; then
  docs_path="$RELEASE_TAG"
else
  docs_path="latest"
fi

case "$docs_path" in
  latest|v[0-9A-Za-z._-]*) ;;
  *) echo "Unsupported documentation path: $docs_path" >&2; exit 1 ;;
esac
```

Fetch `origin/gh-pages`; create a local branch from it when present, otherwise create an orphan `gh-pages` branch and remove the source checkout from the index. Remove only `$docs_path`, copy the downloaded HTML into that directory, create `.nojekyll`, commit if staged content changed, and push `HEAD:gh-pages`. Set `RELEASE_TAG` from `github.event.release.tag_name` through the job environment rather than interpolating it into shell source.

- [ ] **Step 4: Upload and deploy the complete merged tree**

After the branch update, export the committed tree with `git archive HEAD` into a temporary `pages-site` directory, upload that directory with `actions/upload-pages-artifact@v5`, and keep the existing `actions/deploy-pages@v4` deployment step. Do not upload the repository checkout or `.git` directory.

- [ ] **Step 5: Validate the workflow**

Run the repository's configured pre-commit checks for the modified workflow:

```bash
pre-commit run --files .github/workflows/deploy-docs.yml
```

Run the local documentation build:

```bash
make docs
```

Inspect the final diff to confirm only `.github/workflows/deploy-docs.yml` changes for implementation and that the release/PyPI workflow is untouched. Verify the Bash merge logic in a temporary local git repository with `latest`, `v0.0.7`, and `v0.0.8` directories, checking that each update preserves the other directories.

- [ ] **Step 6: Commit**

```bash
git add .github/workflows/deploy-docs.yml
git commit -m "Deploy versioned documentation"
```
