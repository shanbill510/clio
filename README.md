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

## Project layout

| Path | What it holds |
| --- | --- |
| `index.html` | The whole site: content, styles and code |
| `data/edits.json` | Approved additions on top of the built-in content: portraits, new items, links, sources, citations |
| `img/` | Scans of primary sources |
| `img/portraits/` | Public-domain portraits, credited in `data/edits.json` and [CREDITS.md](CREDITS.md) |
| `tools/check.mjs` | Checks the code and data. Run with `node tools/check.mjs` |
| `tests/` | Browser tests for maintainers (Python and Playwright) |

## Licences

- Code: [MIT](LICENSE).
- Clio's own text: [CC BY-SA 4.0](CONTENT-LICENSE.md).
- Primary sources and scans: public domain, credited on each record. See [CREDITS.md](CREDITS.md).
