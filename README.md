# Apratim Bajpai — portfolio

Live site: [ape12b.github.io](https://ape12b.github.io/)

A static GitHub Pages portfolio for research, applied AI and engineering projects, and the Kalpa View documentary channel. No account, build server, API keys, or package installation are required.

## Run and maintain

```sh
python -m http.server 8000
```

Open `http://localhost:8000/`. The main page is `index.html`, and the print-ready CV is `resume.html`; `about.html` preserves an older inbound URL.

- The monochrome home page uses local photographs, project graphics and the League Spartan font. An optional 3D viewer lazily downloads the original Prose & Plunder whale only when requested; the poster remains as a fallback.
- Published film links should point to the actual channel, documentary or playlist. Unreleased projects remain labeled as in development, not linked to speculative URLs.
- Project descriptions distinguish research baselines, course work, personal prototypes, and published evaluations. Do not turn regression results into customer adoption or accuracy claims.
- Keep the license and original template attribution files. Preserve asset and font licenses.

## Verify a change

```sh
python scripts/check_portfolio.py
```

The dependency-free offline check covers the three maintained pages, local href/src/poster and inline CSS references, duplicate IDs, accessibility associations, image alt attributes, safe new-tab links, and the five distinct Kalpa View destinations. It detects the missing-link issue that prompted the December 2026 update. It does not make external HTTP requests or prove external site availability.

For visual/interaction changes, also open the local site on desktop and phone-width viewports. Try the project gallery with mouse and arrow keys, the print CV, the film links, and the whale modal (poster, optional model load, close/focus restoration). Verify the live GitHub Pages deployment before claiming completion.

Historical files such as `test.html` and `README.txt` are retained; the latter records original template attribution. They are not current navigation entry points.
