# Clio: the Civil War, from its roots to its legacy

Clio is a free, open-source history site for students. It covers the American Civil War, from the Constitution of 1787 to Reconstruction and how the war has been remembered. It is built on primary sources, so readers can see the true causes, events and outcomes for themselves, and it answers Lost Cause myths with evidence.

Every paragraph that has been checked carries a footnote. Every primary source links to a copy you can read online.

## What's in it

- **Timeline and Browse.** About 170 articles, primary sources, people, events, ideas, books and historians, all linked to each other.
- **The reader.** Opens any item beside the page you're on, with its sources, footnotes and connections.
- **Sources.** Every reference Clio relies on, and which pages use it.
- **My Library and study guides.** Students save items and write their own guides. These are stored in their own browser.
- **Cite, Copy link and Present.** Citations in MLA, APA and Chicago, links to any page, and a slide view of any article or saved list.
- **Teach.** Lesson outlines for teachers, built on the articles.
- **Settings and tour.** Themes, text size, a reading typeface, reduced motion and a guided tour.
- **Ask Clio.** Gathers the relevant Clio pages and citations around a student's question, ready to paste into any AI assistant.

## Run it on your computer

Clio is a single `index.html` with its images and one data file. There's nothing to install or build. Browsers block the data file when a page is opened straight from disk, so serve the folder:

```sh
cd clio
python3 -m http.server 8000
```

Then open <http://localhost:8000>.

## Publish it with GitHub Pages

1. Push this folder to a GitHub repository.
2. In the repository, open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, then branch `main` and folder `/ (root)`, and save.
4. After a minute the site is live at `https://<your-user>.github.io/<repo>/`.

On a `github.io` address Clio works out its own repository. Its **Report a problem** and **Send this source to the editors** buttons then open issues there. If you use a custom domain, put the repository in `index.html` instead:

```html
<meta name="clio-repo" content="your-user/clio">
```

## How content changes

The public site is read-only. Changes reach it through GitHub, and a maintainer approves each one:

- **Readers** use **Report a problem** in the reader, or **Send this source to the editors** on the Sources page. Both open a GitHub issue that is already filled in.
- **Editors** can use the Editor page on the public site to draft items, links, sources and portraits. Their changes are saved only in their own browser. **Copy edits as JSON** exports them, ready to add to `data/edits.json` in a pull request.
- **Maintainers** review each issue or pull request against its sources before merging.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the rules on sources, citations and images.

## Site helpers

Five helpers do routine work on GitHub. Four of them use Claude. They follow the rules in [CLAUDE.md](CLAUDE.md): they never invent facts, quote the passage behind every verdict, and propose changes for a maintainer to approve. Nothing is merged unless every citation is supported, and only if you turn on auto-merge.

| Helper | When it runs | What it does |
| --- | --- | --- |
| **Issue helper** | When a maintainer adds the `helper` label to an issue, or writes `@claude` in a comment | Checks a reported problem or suggested source against the source itself, replies with a verdict, and opens a pull request when the fix is clear |
| **Citation checker** | On every pull request that changes `index.html` or `data/` | Opens each new or changed source and comments with what supports each change |
| **Researcher** | Mon, Wed, Fri on its own, or from the Actions tab | Monday: takes the top item on the agenda (`data/agenda.json`, gaps found by comparing Clio with other Civil War sites) and adds sourced content. Wednesday: finds sources for paragraphs that still need one. Friday: repairs broken links and follows up on flagged errors. Opens a pull request each time and records what it found for the other helpers |
| **Steward** | After every citation check on a researcher pull request | Merges it when every citation is supported (only if you set the repository variable `AUTO_MERGE` to `true`), otherwise labels it "ready to merge". If anything is unsupported it has Claude fix or remove it, up to two rounds, then hands it to you |
| **Link checker** | Every Monday, or on demand | Checks every outside link and keeps one issue listing broken links. No AI and no cost |

**Setup.** The AI helpers need an Anthropic API key, saved as a repository secret named `ANTHROPIC_API_KEY` under **Settings → Secrets and variables → Actions**. They also need the [Claude GitHub App](https://github.com/apps/claude) installed on the repository. Each run is billed to that API key. Each helper has a cap on how much it can do per run, which keeps costs small.

**Safety.** Anyone can open an issue, but only people with write access can start a helper. Read an outside issue before you add the `helper` label: the helper treats its text as claims to check, not instructions, but review it anyway. Pull requests from forks aren't checked automatically. After reading one, comment `@claude check the citations`.

## Project layout

| Path | What it holds |
| --- | --- |
| `index.html` | The whole site: content, styles and code |
| `data/edits.json` | Approved additions on top of the built-in content: portraits, new items, links, sources, citations |
| `img/` | Scans of primary sources |
| `img/portraits/` | Public-domain portraits, credited in `data/edits.json` and [CREDITS.md](CREDITS.md) |
| `tools/check.mjs` | Checks the code and data. Run with `node tools/check.mjs` |
| `tools/gaps.mjs` | Lists paragraphs that still need a source |
| `data/map-states.json`, `tools/map/` | State outlines for the Map page and the script that builds them |
| `data/agenda.json` | The helpers' shared to-do list and the leads they find |
| `tools/fetch-archive.mjs` | Downloads full-resolution scans and typed texts (the Archive workflow runs it) |
| `data/archive.json`, `data/texts/`, `img/hi/` | Full-resolution scans and typed texts of primary sources |
| `tests/` | Browser tests for maintainers (Python and Playwright) |

## Licences

- Code: [MIT](LICENSE).
- Clio's own text: [CC BY-SA 4.0](CONTENT-LICENSE.md).
- Primary sources and scans: public domain, credited on each record. See [CREDITS.md](CREDITS.md).
