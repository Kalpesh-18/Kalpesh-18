# Third-party components and service dependencies

## Runtime and automation

- Python 3.12+: Python standard library only. There are no required third-party pip packages.
- Git and GitHub CLI: used by the GitHub Actions runner for checkout/credential-assisted publication, not needed for local render-only generation.
- GitHub Actions: `actions/checkout` pinned to `11d5960a326750d5838078e36cf38b85af677262` (v4), and `actions/setup-python` pinned to `a26af69be951a213d495a4c3e4e4022e16d87065` (v5). The workflow records pins to avoid unreviewed action changes. Review and test a pin before upgrading it.

## Icons and artwork

The repository vendors a selected set of SVG paths from the Simple Icons project, source commit `bdb4f106a53f2468024038146b41b590200caa87`:
https://github.com/simple-icons/simple-icons/tree/bdb4f106a53f2468024038146b41b590200caa87/icons

The accompanying project CC0 license is preserved at `assets/icons/LICENSE.md`. Third-party product logos remain subject to their respective trademark guidelines; the logos identify the technologies, not sponsorship or endorsement. Other SVG visuals are generated from the local profile renderer and its normalized metrics. No remote fonts or remote stat-card image services are required.

## Public data endpoints

- GitHub REST API and GraphQL API, with the public GitHub contribution calendar as fallback.
- LeetCode public profile GraphQL queries, an undocumented interface that may change.
- Supernova's public Hashnode RSS feed.
- Kaggle public profile and dataset/notebook listings (some data may require authentication and is therefore currently unavailable).

The source collectors use bounded requests, validation and last-good snapshots. They do not require personal tokens, API keys or third-party SaaS subscriptions. GitHub Actions uses the repository-provided token. Public endpoint availability and GitHub's hosted runner limits remain external dependencies.

## Optional QA tooling

The private QA materials contain optional audit scripts used locally with Python, PyYAML, Pillow, Inkscape and lxml. These are **not** needed to generate or deploy the public README. Static preview screenshots are raster exports, not live browser captures.
