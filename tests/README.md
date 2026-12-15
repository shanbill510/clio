# Browser tests

Tests for maintainers. They drive Clio in a headless browser and print `errors []` when they pass.

```sh
pip install playwright
python -m playwright install chromium
python3 -m http.server 8000        # in the repository root, in another terminal
python3 tests/tstream.py           # or any other test
```

Set `CLIO_URL` to test another address, such as the live site:

```sh
CLIO_URL=https://your-user.github.io/clio/index.html python3 tests/tstream.py
```

| Test | Covers |
| --- | --- |
| `tstream.py` | Reader, Browse, search, deep links |
| `ted.py` | Editor: portraits, items, connections, data check |
| `tpick.py` | The item picker |
| `tguide.py` | Study guides |
| `tsrc.py` | Sources page and suggestions, with a stand-in AI |
| `tset.py` | Settings, tour and Ask Clio, with a stand-in AI |
| `tdesign.py` | Menu, chips, timeline caption, inline additions, date check |
| `tasks.py` | A student's paper, presentation and class workflow |
| `tdeep.py` | Page links opening the reader as the site loads, with a repository set |
| `tstatic.py` | Public-site behaviour: data file, portraits, GitHub links, Ask Clio copy |

Screenshots go to `tests/out/`, which git ignores.
