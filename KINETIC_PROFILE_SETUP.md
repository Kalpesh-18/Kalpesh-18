# Editorial GitHub profile — motion edition

This motion edition preserves the deployed editorial profile and adds an original sensor-probe rover, a looping public-activity ticker, a staged workflow and a professional journey. It keeps the data collectors and the existing 24-hour Actions workflow unchanged. No separate hosting or third-party card service is required.

## 1. Review and install the update

The motion edition includes source, generated light/dark and desktop/mobile SVGs, and tests. Review the proposed branch before merging it into the default branch. No snapshot or update-workflow changes are needed.

From a clean checkout of the proposed branch, regenerate and validate without calling external providers:

    python -m scripts.update_profile --render-only
    python -m unittest discover -s tests -v
    python -m scripts.validate
    git diff --check

The pipeline uses Python 3.12 and the standard library; no pip packages are needed. Review the rendered branch README at desktop and mobile sizes, including light and dark appearance, before merging.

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

The original signal-inspired visual language is a warm-paper/forest-ink editorial experience, with adaptive dark mode, serif headings, structured technical disciplines, a data-to-insight illustration, and four purposeful animated panels. The source artwork is custom, not copied from another profile. The style benchmark was https://github.com/Siddita: coherent palette, editorial typography, purposeful motion and a clear narrative.

The main flow is professional identity, moving public-activity highlights, technical practice, workflow, professional journey, public activity, recent Supernova writing, and research. The full toolkit is a compact two-column desktop layout with a separate mobile layout. GitHub, LeetCode, Kaggle and Supernova each have their own native disclosure. The latest Supernova article is featured; earlier articles appear under Earlier writing. The research card links directly to its DOI and includes the authors. The portfolio link points to the current /portfolio/ site. Public projects are not repeated in the README; use GitHub's native pins and repository list. No employer project names or private repository details are added.

Desktop and mobile variants are generated for each full-width panel. The image sources select the mobile layout when the viewport is at most 700px, and respect the viewer's light/dark preference. At narrow widths, the content reorganizes rather than uniformly shrinking the desktop artwork. Navigation buttons retain two theme variants. CSS animations loop without scripts; the prefers-reduced-motion media query disables motion. The ticker uses verified snapshot values, not unverifiable business impact. The complete public metrics remain available in the static activity section. GitHub controls image rendering, and the README cannot add JavaScript playback controls. Meaningful alt text describes each visual.

## 4. Source of truth and maintenance

- config/profile.json — identity, headline, professional focus, workflow labels, public identifiers, research and link destinations.
- config/journey.json — public education, professional experience and current focus; no project details.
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

- Run the existing unit tests and validator to check all referenced SVGs, theme parity, local-only assets, managed README boundaries and privacy rules.
- The four motion panels share the same static, accessible text across themes and support reduced motion. The carousel-like ticker is decorative; source dates and full public activity remain available in the activity panel.
- Review the GitHub-hosted animation playback before merging. The existing daily refresh can first be run with publish=false on the selected branch.
- No workflow, data snapshot, or other projects have been modified.
