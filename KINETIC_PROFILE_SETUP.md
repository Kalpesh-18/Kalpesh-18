# Editorial GitHub profile — setup and maintenance

This update replaces the visible magic-themed README with an original editorial-style profile for **Kalpesh-18/Kalpesh-18**. The source and illustrations are generated from configuration and normalized, verified public snapshots. It keeps the existing data collectors and 24-hour Actions schedule. No separate hosting or third-party card service is required.

## 1. Install the update

The ZIP is an overlay against the public repository inspected on 1 January 2027 (default branch main; original README blob b5b22c6efe4215c654fc62352f8a4d994258c70f). It contains the updated README, source, configuration, workflow, tests and new generated assets. Existing snapshots, repository history, licenses and prior assets are not deleted. It can also be applied over the previous visual redesigns if the original collector files and snapshots are still present.

### Windows PowerShell

Use a clean local clone of your profile repository, or clone it if you do not already have one. In Downloads:

    Set-Location "$HOME\Downloads"
    Expand-Archive -LiteralPath ".\Signal-Editorial-Update.zip" -DestinationPath ".\Signal-Editorial-Update"
    git clone https://github.com/Kalpesh-18/Kalpesh-18.git
    Set-Location ".\Kalpesh-18"
    git status --short
    git branch --show-current

If using your existing clone, skip the clone command and change to its local directory. Review any local modifications first. The next command overlays the changed files, including the hidden .github directory. If your README or other destination files have new edits, merge those deliberately rather than copying blindly.

    Get-ChildItem -LiteralPath "$HOME\Downloads\Signal-Editorial-Update" -Force | Copy-Item -Destination . -Recurse -Force
    py -3.12 -m unittest discover -s tests -v
    py -3.12 -m scripts.update_profile --render-only
    py -3.12 -m scripts.validate
    git status --short
    git diff -- README.md

The pipeline uses Python 3.12 and the standard library; no pip packages are needed. If the Python launcher is unavailable, use your verified Python 3.12 environment. The render-only command regenerates the profile using whatever valid snapshots already exist in your repository.

After review and approval:

    git add -- README.md KINETIC_PROFILE_SETUP.md build.py config scripts tests assets/light assets/dark .github/workflows/kinetic-profile-update.yml
    git diff --cached --stat
    git diff --cached --check
    git commit -m "Redesign GitHub profile with editorial signal identity"
    git push origin main

Use the actual default branch if it differs. Do not force-push if another change has reached the remote. No commit or push was performed on your behalf.

## 2. Daily updates

In **Actions → Refresh Profile**, select the default branch, Run workflow, then set publish to false for a validation-only run. After verifying the logs, run publish=true on the default branch or let the scheduled run publish automatically. The cron expression is 17 0 * * * (00:17 UTC / 05:47 IST every day). GitHub's scheduling can be delayed and public-repository schedules can pause following extended inactivity.

The job validates on a manually selected branch of the owner repository; publication remains restricted to the default branch. A dry run or non-default branch explicitly explains why publication is skipped. The job will not run in another repository or fork. This avoids silently skipping the entire refresh when testing on a feature branch while keeping automatic publication guarded.

- Built-in GitHub Actions token, scoped contents:write on the refresh job. No personal access token is needed for basic public data collection.
- Only README, generated assets/light and assets/dark, and normalized snapshots may be committed automatically.
- The commit is skipped when those files have not changed. Pushes are never forced.
- Branch protection or restricted workflow permissions can block publication. Review Actions logs rather than weakening security rules solely for this workflow.
- A failed provider retains the last good snapshot; unavailable data with no snapshot is labelled N/A, not fabricated or converted to zero.

Local testing and refresh:

    python -m scripts.update_profile --render-only
    python -m scripts.update_profile
    python -m scripts.update_profile --source leetcode --strict
    python -m scripts.validate

These commands write local files only.

## 3. Visual system

The original signal-inspired visual language is a warm-paper/forest-ink editorial experience, with adaptive dark mode, serif headings, structured technical disciplines, a data-to-insight illustration, and two short non-looping animations. The source artwork is custom, not copied from another profile. The style benchmark was https://github.com/Siddita: coherent palette, editorial typography, purposeful motion and a clear narrative.

The main flow is professional identity, technical practice and approach, public activity, recent Supernova writing, and research. The full skill inventory and detailed platform analytics are in native disclosures. Research and article cards are individually linked. Public projects are not repeated in the README; use GitHub's native pins and repository list. No employer project names or private repository details are added.

Desktop and mobile variants are generated for each full-width panel. The image sources select the mobile layout when the viewport is at most 700px, and respect the viewer's light/dark preference. At narrow widths, the content reorganizes rather than uniformly shrinking the desktop artwork. Navigation buttons retain two theme variants. CSS animation is script-free and finite; reduced-motion disables it, and all content remains visible without motion. Meaningful alt text describes each visual.

## 4. Source of truth and maintenance

- config/profile.json — identity, headline, professional focus, workflow labels, public identifiers, research and link destinations.
- config/skills.json — the complete toolkit; it is rendered into the collapsed skill section.
- config/theme.json — light and dark palettes.
- scripts/render.py — deterministic local SVG renderer and five KINETIC-managed README blocks. Keep marker pairs unique, intact and in order.
- scripts/collectors.py — the existing provider adapters.
- scripts/validate.py — marker, local image, theme parity, allowed markup, safe SVG and privacy checks.
- data/snapshots/ — normalized last-known-good public observations. Do not add credentials or raw private data.
- build.py — compatibility entry point for regenerating the visuals without any network access.

## 5. Data coverage

| Platform | Displayed detail |
|---|---|
| GitHub | Original/public repo counts, stars and forks, followers, primary languages by repo, visible contribution totals, active days, streak, and category aggregates when verified |
| LeetCode | Solved/attempted by difficulty, listed questions, accepted/recorded submissions, badges, rating, contests, rank, historical trajectory and recent active days |
| Kaggle | Verified public profile and dataset/notebook listing availability; listing engagement only when all returned records contain verified fields |
| Supernova | Up to three recent linked articles with dates and estimated reading time; in detailed statistics, tags and article counts within the current RSS feed |

Dates are the observation dates of retained data, not a daily job heartbeat. GitHub repository language counts do not measure skill proficiency; native GitHub contribution heatmap is not duplicated. Kaggle notebook listing remained unavailable during the live smoke test, and unverified competition rankings/medals are not invented. Hashnode RSS does not verify lifetime readership.

## 6. Validation and limitations

- 23 automated tests passed, including snapshot outage resilience and reproducible generation.
- GitHub Markdown rendering API returned HTTP 200 and preserved the theme/mobile source queries and both native disclosures.
- All 58 referenced SVG files were parsed, statically rasterized and measured for text bounds and unintended text overlaps.
- Live collectors were smoke-tested in a separate local copy; available GitHub, LeetCode, Supernova and Kaggle profile/dataset sources succeeded. Kaggle notebook coverage remained unavailable.
- The offline HTML preview includes local embedded artwork and theme/width controls. Its JavaScript syntax was checked. Direct hosted GitHub rendering, live animation playback, preview browser interactions and Actions execution should be reviewed after installation because the local browser binary was unavailable during browser testing.

The preview and ZIP are separate downloads. Do not copy the preview into the public repository unless you intentionally want to host it. Prior unused assets remain on disk for recovery and are not referenced in the new README.
