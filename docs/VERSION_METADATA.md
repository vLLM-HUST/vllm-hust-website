# Version Metadata Maintenance

## Source of Truth

- All release banner, Quick Start copy, and project repository revisions are managed in
  `data/version_meta.json`.
- Do not edit release/quickstart copy directly in `README.md` for normal updates.
- For `vllm-hust`, do not reuse package versions from the SageLLM/ivllm repository family. The
  website should identify the current vllm-hust repository revision or a verified vllm-hust release.
- The default assumption is that `vllm-hust` may eventually upstream some of its optimizations back
  to official `vllm`. Version copy should therefore preserve upstream mergeability semantics instead
  of implying a permanent, independently versioned downstream product line.
- Development builds may carry upstream prerelease or dev identifiers. Avoid presenting an old PyPI
  package version as the current project version unless it is explicitly the artifact being
  discussed.

## Leaderboard Version Display Contract

- Main leaderboard table version cells are intentionally compact summaries. They should optimize for
  scanability and keep composite stack versions in a concise, normalized form such as
  `v0.17.2.post1 + v0.18.0.post1`.
- Expanded leaderboard details are intentionally more detailed than the table. Detail-only version
  fields, including the displayed version summary, build variant summary, and component version
  rows, should preserve richer PEP-style detail whenever provenance is available, such as
  `v0.17.2.post1.d6fe8f2f + v0.18.0.post1.85927fef` or
  `v0.20.1rc1.dev314.64ff561c + v0.1.0.dev2792.c56ccf1e`.
- Only version substrings should change between the compact table view and the detailed panels.
  Labels, explanatory copy, and other non-version metadata should remain unchanged.
- Keep the compact table formatter and the detailed detail formatter as separate code paths. Do not
  reuse the detail formatter in the main table, and do not collapse detail views back to the compact
  formatter.
- Any future leaderboard version-rendering change must preserve this contract and update the
  regression coverage in `tests/test_site_structure.py`.

## Update Flow

1. Submit metadata and curated issue changes to the
   [benchmark publication](https://github.com/vLLM-HUST/llm-workloads-and-benchmarks/tree/main/website-publication).
   Keep source revisions, verification dates and registry identity separate. A registry release
   alone does not establish runtime compatibility.

1. After merge, follow the
   [publication revision procedure](REPOSITORY_MAINTENANCE.md#publication-revisions) to pin the
   reviewed commit. Website PRs must leave `data/` unchanged.

1. To preview the README, check out the pinned benchmark revision in `.benchmark-source` and run

   ```bash
   python scripts/sync_version_meta.py --readme-only \
     --metadata .benchmark-source/website-publication/data/version_meta.json
   bash scripts/check_stale_versions.sh
   ```

## Curated issue history and freshness

- `data/issues.json` is a curated subset, not a complete live issue tracker. Open issues alone count
  in active metrics. Closed records remain in a collapsed archive with GitHub state and merge dates.
- `curated_at` records when the historical progress/acceptance evidence was assembled; refreshes
  preserve those fields. GitHub closure or PR merge does not mark acceptance criteria as met.
- `last_updated` is the latest successful GitHub verification. Both Issues and Versions warn when
  their timestamp is invalid, in the future, or more than seven days old. Follow source links for
  real-time status. API failure leaves the previous snapshot intact rather than publishing zeros.
- Refresh does not mutate upstream issues, PRs, production receipts, or runtime deployments.

## Automation

- [Sync Version Metadata](../.github/workflows/sync-version-meta.yml) runs every six hours and on
  manual dispatch. It renders and validates the README, saves a preview artifact and opens or
  updates a README-only pull request when the content changes.
- [Check stale versions](../.github/workflows/check-stale-versions.yml) checks version consistency.
  Check the snapshot timestamps on Issues and Versions before relying on repository status.

## Browser regression

The `ci` browser job serves the exact checkout and checks five pages at 1440×1000 and 390×844, under
both system color preferences. It checks real composed text contrast, visible anchors, keyboard
disclosure/filter focus, language persistence, archived issue metrics, and Versions error, empty and
stale states. Those failure cases use explicit request fault injection; normal screenshots use the
unmodified page data. Achievements must not request leaderboard or contributor datasets.

To repeat against the deployed site, install Playwright and its Chromium, then run:

```bash
python -m pip install playwright
python -m playwright install chromium
python scripts/verify_site_browser.py --url https://vllm-hust.sage.org.ai/
```

Screenshots and computed values go under `output/playwright/site-repair/` (ignored runtime output).
`--browser` can select an existing Chromium executable. Each navigation and assertion has a bounded
timeout; no `networkidle` wait is used.

## Stale-reference allowlist

- File: `scripts/stale_version_allowlist.txt`
- Add one regex per line for known exceptions when stale check should ignore a line.
- Keep allowlist minimal to avoid masking real regressions.
