# Editorial GitHub profile v1.1 — setup and maintenance

This polish release preserves the deployed editorial profile and improves its hierarchy, analytics, links and writing presentation. It keeps original animations, data collectors and the existing 24-hour Actions workflow unchanged. No separate hosting or third-party card service is required.

## 1. Install the update

The ZIP is a changed-file overlay against the public main branch inspected on 1 January 2027 (README blob fab56872873f4e1913b5a6a2bd1c3b8d4865193c). It contains only updated source, configuration, tests, setup documentation and generated assets; existing workflow, snapshots and unrelated files are preserved. Merge any newer local or remote edits deliberately.

### Windows PowerShell

Use a clean local clone of your profile repository, or clone it if you do not already have one. In Downloads:

    Set-Location "$HOME\Downloads"
    Expand-Archive -LiteralPath ".\Signal-Editorial-v1.1-Update.zip" -DestinationPath ".\Signal-Editorial-v1.1-Update"
    git clone https://github.com/Kalpesh-18/Kalpesh-18.git
    Set-Location ".\Kalpesh-18"
    git status --short
    git branch --show-current

If using your existing clone, skip the clone command and change to its local directory. Review any local modifications first. The next command overlays the changed files, including the hidden .github directory. If your README or other destination files have new edits, merge those deliberately rather than copying blindly.

    Get-ChildItem -LiteralPath "$HOME\Downloads\Signal-Editorial-v1.1-Update" -Force | Copy-Item -Destination . -Recurse -Force
    py -3.12 -m unittest discover -s tests -v
    py -3.12 -m scripts.update_profile --render-only
    py -3.12 -m scripts.validate
    git status --short
    git diff -- README.md

The pipeline uses Python 3.12 and the standard library; no pip packages are needed. If the Python launcher is unavailable, use your verified Python 3.12 environment. The render-only command regenerates the profile using whatever valid snapshots already exist in your repository.

After review and approval:

    git add -- README.md KINETIC_PROFILE_SETUP.md config/profile.json scripts/render.py scripts/validate.py tests/test_profile.py assets/light assets/dark
    git diff --cached --stat
    git diff --cached --check
    git commit -m "Polish editorial profile hierarchy and analytics"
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

The main flow is professional identity, technical practice and approach, public activity, recent Supernova writing, and research. The full toolkit is a compact two-column desktop layout with a separate mobile layout. GitHub, LeetCode, Kaggle and Supernova each have their own native disclosure. The latest Supernova article is featured; earlier articles appear under Earlier writing. The research card links directly to its DOI and includes the authors. The portfolio link points to the current /portfolio/ site. Public projects are not repeated in the README; use GitHub's native pins and repository list. No employer project names or private repository details are added.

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
| Supernova | Newest article featured, up to four earlier linked articles in a disclosure, with dates and estimated reading time; tags and article counts within the current RSS feed |

Dates are the observation dates of retained data, not a daily job heartbeat. GitHub repository language counts do not measure skill proficiency; native GitHub contribution heatmap is not duplicated. Kaggle notebook listing remained unavailable during the live smoke test, and unverified competition rankings/medals are not invented. Hashnode RSS does not verify lifetime readership.

## 6. Native GitHub profile polish (manual)

The repository README cannot change the profile sidebar or native pinned repositories. Apply these separately after reviewing the public profile.

1. Settings → Public profile: set the proposed bio to "Data Scientist | Generative AI, Machine Learning & Signal Intelligence". Set the website to https://kalpesh-18.github.io/portfolio/. Remove the X/Twitter link if you still prefer not to display it.
2. On your profile, select Customize your pins. Prefer original, relevant public repositories over unrelated forks. Suggested candidates (review their current content first): portfolio, Kaggle, Blogs, Multimodal-Finger-to-Note-Music-Transcription, Verfiable-Credentials and Kalpesh-18. If a repository is outdated or incomplete, leave it unpinned rather than filling every slot.
3. Update the native About descriptions and topics for the pinned repositories. Suggested topics: portfolio (portfolio, personal-website); Kaggle (machine-learning, data-science, kaggle); Blogs (technical-writing, learning); Multimodal-Finger-to-Note-Music-Transcription (multimodal, machine-learning); Verfiable-Credentials (verifiable-credentials, blockchain, solana); Kalpesh-18 (github-profile, automation). Only use topics that reflect the actual public content.

## 7. Validation and limitations

- 25 local automated tests passed, including independent disclosures, featured writing on regeneration, feed outage resilience, last-known-good retention and verified metric rendering.
- GitHub Markdown rendering API preserved 17 picture elements, 58 theme/mobile sources and six independent native disclosures with the current feed. Only the featured article is visible by default; no whitespace is inside navigation anchors.
- All 58 referenced SVGs were measured for text bounds and unintended text overlaps, and statically rasterized in both themes and across desktop/mobile widths. Original artwork and animations remain unchanged.
- The ZIP contains no workflow or snapshot changes. GitHub Actions will execute the same collectors and generate all current and future articles from the feed. The daily job itself must be verified after installation, and can first run with publish=false.
- This release uses the retained deployed snapshots, rather than inventing or fetching new metrics. Kaggle notebooks remain N/A when unavailable. Competition ranks/medals and lifetime Hashnode readership remain unverified.
- The offline HTML preview includes the exact rendered Markdown fragment, locally embedded artwork and theme/width controls. JavaScript syntax was checked. Post-install live hosted rendering, animation playback and preview interaction should be reviewed; local browser runtime was unavailable.

The preview and ZIP are separate downloads. Do not copy the preview into the public repository. Existing unused assets remain on disk; no files are deleted.
