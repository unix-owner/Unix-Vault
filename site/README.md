# Unix Vault website

This folder is the complete, dependency-free static Unix Vault website. It is plain HTML, CSS, JavaScript, SVG and self-hosted WOFF2 fonts - no framework, no bundler and no third-party runtime scripts.

- **Landing page** (`index.html`) - hero, feature overview, scripted chat simulator, searchable catalog explorer, 20-question FAQ.
- **Documentation** (`docs/`) - 20 pages across five groups, plus `docs/index.html` / `docs/overview.html`.
- **Course** (`learn/`) - one plan page and 10 module pages covering 100 lessons with 400 tutorial steps. Each lesson has an explanation, tutorial, how-it-works section and a completion checkpoint.
- **Other** - `404.html` and the generated `assets/js/catalog-data.js`.

## Preview locally

From this folder:

```powershell
python -m http.server 8080 --bind 127.0.0.1
```

Open <http://localhost:8080/>. Stop the server with `Ctrl+C`.

## Rebuild

The generated pages and `assets/js/catalog-data.js` come from `site_src/` and the repository's `plugins.txt`. From the repository root:

```powershell
python site_src/build.py
```

Run this after editing `site_src/`, `plugins.txt` or the lessons (use `python -X utf8 site_src/build.py` on Windows). Do not hand-edit generated HTML. Hand-written assets live under `site/assets/` (`css/site.css`, `js/site.js`, fonts, logo SVGs). Design artifacts from FigCraft are in `../figcraft/`.

## Notes

- **Simulator:** demo only - it writes nothing to disk, ignores empty replies, and only implements Settings 7-10 and `b`. It uses the real 91-entry catalog and mirrors the chat protocol's suggestion scoring, fallback picks, binding expansion rules and the S41 companion-apps prompt. Because the browser cannot inspect your machine, S41 always lists the apps and toolchains the picked MCPs need; simulated `y`/`n` install nothing.
- **Course progress:** stored only in browser `localStorage` under `unix-vault-course-v1` (`{"version":1,"done":{"1":true}}`). Marking lessons done updates the plan, module and sidebar progress bars.
- **Catalog explorer:** `assets/js/catalog-data.js` is generated from `plugins.txt` by the build script; edit the catalog and rebuild instead of editing that file.
- **Fonts:** Space Grotesk, Manrope and JetBrains Mono, self-hosted under the SIL Open Font License.
- **Repo:** <https://github.com/larppear67-alt/Unix-Vault> - MIT licence.
