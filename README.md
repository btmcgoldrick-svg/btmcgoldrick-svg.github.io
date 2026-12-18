# Site builder (btmcgoldrick-svg.github.io)

This branch holds the program that generates the published site on `main`, plus everything it reads:
the page data exported from Readymag (`serverdata.json`, `widgets.json`), the original full-size images and
media, and the page template, styles and script. GitHub Pages publishes `main` only, so nothing here is served.

## Rebuild the site

```sh
pip install pillow numpy
npm install @fontsource/space-mono @fontsource/syne-mono @fontsource/courier-prime          # self-hosted web fonts, read from node_modules/@fontsource
git clone -b main https://github.com/btmcgoldrick-svg/btmcgoldrick-svg.github.io site
OUT=$PWD/site FONTSOURCE=$PWD/node_modules/@fontsource python3 build.py
cd site && git add -A && git commit -m "Rebuild" && git push
```

All layout changes (positions, sizes, flowers, menus) are made in `build.py`, `site.css`, `site.js` and
`template.html`, then rebuilt; edit those rather than the generated pages on `main`.
