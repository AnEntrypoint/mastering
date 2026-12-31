# mastering

A working guide to mastering finished mixes: what to do in which order, how far each move can be pushed, and what goes wrong past the ends. With loudness by outlet, delivery formats and worked chains by style.

Site: https://anentrypoint.github.io/mastering/

- `site/data/<slug>.json` holds one page each. `site/data/_SCHEMA.md` says how a page is written, `site/data/_map.json` lists sections and pages.
- `python3 tools/build.py` checks every page and writes the HTML, `site/index.html`, `site/data/index.json` and `site/llms.txt`. Commit what it writes. `python3 tools/check_links.py` checks the links.
- `site/films/` holds the films of `site/videos.html` with captions and pictures; `site/data/_films.json` lists them in order.
- Programs start at `site/data/index.json` or `site/llms.txt`.

Static files in `site/`, no build step on the server. Every push to `main` deploys them through `.github/workflows/pages.yml`.

Preview locally:

    python3 -m http.server -d site 8000
