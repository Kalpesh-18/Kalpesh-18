# Kinetic Intelligence — maintenance guide

This is the public GitHub profile for **Kalpesh-18/Kalpesh-18**. The README and its visuals are served from this repository; no third-party stats-card service or separate hosting is required.

## Installation (after review)

Copy the *contents* of the distribution's `profile-repo/` directory into your existing local clone of the profile repository, preserving the hidden `.github/` directory. Review the diff before committing. If a destination path already exists, review and merge it rather than blindly overwriting it. Do not copy the archive's private backup or previews into the repository.

### Windows PowerShell walkthrough

These commands assume you downloaded the public-only `Kinetic-Intelligence-Final.zip` into Downloads. Use a fresh directory for extraction and a fresh clone so no unrelated local changes are overwritten. If the repo has changed, inspect and merge rather than overwriting conflicts. The remote root was checked on 1 January 2027: `main` contained the original `README.md` only.

    Set-Location "$HOME\Downloads"
    Expand-Archive -LiteralPath ".\Kinetic-Intelligence-Final.zip" -DestinationPath ".\Kinetic-Intelligence-Final"
    git clone https://github.com/Kalpesh-18/Kalpesh-18.git
    Set-Location ".\Kalpesh-18"
    git status --short
    git branch --show-current

Ensure the clone is clean and on `main`. Do not continue if there are unresolved local changes. Copy only the contents of the extracted public archive, including dotfiles and directories:

    Get-ChildItem -LiteralPath "$HOME\Downloads\Kinetic-Intelligence-Final" -Force | Copy-Item -Destination . -Recurse -Force

Review any conflicts before copying if your clone is not fresh. The archive contains no original README backup, preview, raw provider payload or QA-only materials.

    py -3.12 -m unittest discover -s tests -v
    py -3.12 -m scripts.update_profile --render-only
    py -3.12 -m scripts.validate
    git status --short
    git diff -- README.md

If `py -3.12` is unavailable, install Python 3.12 or use the corresponding `python` command from a verified Python 3.12 environment. No packages need installing.

When you have reviewed and explicitly decided to publish:

    git add -- README.md KINETIC_PROFILE_SETUP.md THIRD_PARTY.md .gitignore .github/workflows/kinetic-profile-update.yml assets config data scripts tests requirements.txt
    git diff --cached --stat
    git diff --cached --check
    git commit -m "Redesign GitHub profile with Kinetic Intelligence"
    git push origin main

These commands are for the owner to run; the assistant has not executed them. If a push is rejected because the remote changed, stop and inspect the remote changes rather than force-pushing.

### Cross-platform local validation

From the repository root, in Python 3.12:

    python -m unittest discover -s tests -v
    python -m scripts.update_profile --render-only
    python -m scripts.validate

The included snapshots and assets make this first render work without network access. To refresh immediately:

    python -m scripts.update_profile

This command writes local files only. It does not commit or push. There are no pip dependencies. An individual provider can be tested with, for example, `python -m scripts.update_profile --source leetcode --strict`. Strict mode exits nonzero when that provider cannot be reached, while preserving validated snapshots.

## Automated publication

The workflow is `.github/workflows/kinetic-profile-update.yml`. Once installed on the default branch with Actions enabled, it runs daily at **00:17 UTC (05:47 IST)**. GitHub's scheduling service can delay runs; public-repository schedules can be disabled after prolonged inactivity.

1. After the initial reviewed changes are committed and pushed by the repository owner, open **Actions → Refresh Kinetic Intelligence**.
2. Check the workflow is enabled. Use **Run workflow** on the default branch with **publish = false** first. Inspect the test, collector and validation steps; failed providers are reported without wiping their last good data.
3. If the dry run succeeds, use publish = true for an immediate real refresh. Scheduled runs publish automatically.
4. The workflow uses the repository's built-in token with the refresh job's `contents: write` permission. No personal token, API keys, third-party account or external hosting is required. Check repository Actions and branch protection policies if the bot cannot push. Do not weaken security rules solely to enable the bot; a rejected push leaves the current profile intact.
5. The workflow commits only the README, generated light/dark visuals and normalized snapshots. It never force-pushes; it skips publication when committed content is unchanged. Publishing is skipped outside the intended repository or default branch.

Manual changes to the README outside the five KINETIC blocks remain intact. To pause automated publication, disable the workflow in the Actions tab. Manual reruns with publish = false remain non-publishing when enabled.

## Data sources and metric definitions

| Source | Collected data | Important limits |
|---|---|---|
| GitHub REST public profile and owned repositories | Public repositories, non-forks/forks, stars and forks received on originals, followers/following, archived repositories, primary language by original repository | A repository count is not a code-volume or proficiency estimate. Private repositories are excluded. |
| GitHub GraphQL contribution collection, with the repository token | Contribution calendar and visible aggregate commits, PRs, issues, reviews, created repositories, and anonymous restricted counts if shared | The token may not be authorized for the GraphQL view. Falls back to the public profile calendar. No private repository names/content. Category totals need not sum to the calendar. |
| GitHub's public contribution calendar | Visible calendar total, active days, longest streak and busiest day | Parsed dates and the displayed total must agree; otherwise retain last snapshot. Actual range is printed. |
| LeetCode public GraphQL | Solved and attempted unique problems by difficulty, accepted and recorded submissions, badge counts and names, contest attendance/rating/rank/history, 365-day submissions | Submission ratio is calculated as accepted divided by recorded submissions, not a headline platform acceptance-rate claim. Public API behavior may change. |
| Supernova RSS | Articles returned in the feed, article dates, tags and estimated reading time (200 words/minute, code omitted), topic counts | Not a lifetime publication total; no views, followers or reactions guessed. |
| Kaggle public profile and listing endpoints | Verified profile, public dataset listing, public notebook listing if accessible, votes/downloads/views if every returned record contains them | Profile and dataset listing verified. Notebook listing returned HTTP 401 during implementation. Competition rankings, medals and engagement are not assumed. No personal credentials used. |

Source observations are dated individually. A failed source does not become zero. Unavailable metrics without a verified snapshot are labelled unavailable. An unchanged source snapshot keeps its original observation date; it is the date the displayed data was last changed/verified into the snapshot, not a daily job heartbeat. Normalized data and local SVG files are the only stored activity payloads. Raw HTML, raw API payloads and authorization tokens are never saved.

Reference endpoints:
- GitHub REST: https://docs.github.com/en/rest
- GitHub GraphQL: https://docs.github.com/en/graphql
- LeetCode: https://leetcode.com/graphql (public profile query; undocumented provider contract)
- Supernova: https://supernova.hashnode.dev/rss.xml
- Kaggle: https://www.kaggle.com/api/v1/datasets/list and https://www.kaggle.com/api/v1/kernels/list

## Updating individual sections

- `README.md`: manually maintain biography, links, interests and research directly outside the automated blocks. Keep the five KINETIC start/end marker pairs unique, ordered and intact. Do not manually edit generated block contents; the next refresh regenerates them.
- `config/profile.json`: account identifiers, link and feed configuration, article list limit, name used by the visual generator. For changed links/biography/research, also edit the human-maintained README sections.
- `config/skills.json`: tool groups, four domain artwork labels and the icon inventory. Keep labels short and validate artwork after changes.
- `config/theme.json`: dark/light palettes.
- `assets/icons/`: vetted Simple Icons source paths and accompanying license. Technology logos identify their respective tools; they do not imply endorsement.
- `scripts/collectors.py`, `scripts/render.py`, `scripts/validate.py`: provider adapters, SVG and managed README renderer, checks.
- **GitHub only:** `python -m scripts.update_profile --source github-profile --source github-activity`. **LeetCode only:** `python -m scripts.update_profile --source leetcode --source leetcode-history`. **Supernova only:** `python -m scripts.update_profile --source supernova`. **Kaggle only:** `python -m scripts.update_profile --source kaggle-profile --source kaggle-datasets --source kaggle-notebooks`. Each updates local files without pushing.
- `data/snapshots/`: public normalized last-good observations. Do not add secrets or private records.

After any configuration edit, run the unit tests, render-only command and validation above. See `THIRD_PARTY.md` for runtime, asset and service dependencies.

## Animation and accessibility

The hero has local CSS/SVG animation with a single playback lasting less than five seconds and a reduced-motion rule. All graphics have alternative text plus light/dark versions; GitHub's `picture` theme media queries select the appropriate asset. The information remains in the README tables and lists even if image animation is disabled. Phase 6 verified the actual GitHub Markdown API output, all 16 SVGs at 320px and 744px content widths, and palette text contrast. The full hosted GitHub mobile/desktop layout, active animation playback and theme switching remain post-installation checks. The distribution includes an offline preview for the owner.

## Recovery

Keep the exact original README in a private location. It contains previously published information that is not allowed in the redesigned README, so do not add it to the new public repository. Its original Git blob SHA-1 is `89f6cb71ada890edefcb288a07d04af329baacfd`. The distribution includes a SHA-256 checksum so the owner can verify the backup.

If a provider changes its schema or becomes unavailable, inspect the workflow summary, adapt the corresponding collector, rerun local tests and review the generated diff. A failed refresh must never substitute a fabricated value for missing data.
