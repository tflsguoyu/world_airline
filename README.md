# World Airlines Collection

A static gallery for the World Airlines Collection: 192 illustrated airline trading cards with list and map views, filters by series/country/region, and lightbox previews.

## GitHub Pages

This repository is ready to publish as a GitHub Pages site from the repository root. The public entry point is `index.html`.

1. Push the repository to GitHub.
2. Open the repository settings.
3. Enable Pages using the `main` branch and `/` root.
4. Visit the Pages URL after GitHub finishes deploying.

## Local Preview

Run a static server from the project root:

```bash
python3 -m http.server 4178 --bind 127.0.0.1
```

Then open:

```text
http://127.0.0.1:4178/
```

## Updating Assets

GitHub Pages does not provide directory listings, so the page loads card images from `assets/site-manifest.json`. The gallery uses lightweight WebP thumbnails by default and keeps the original PNG cards for full-size previews.

After adding or removing PNG card assets, rebuild the manifest:

```bash
python3 scripts/build_card_thumbnails.py
```

## Project Notes

- Final card images live in `assets/card-front-final/`.
- Background artwork lives in `assets/card-front-backgrounds/`.
- WebP thumbnails live in `assets/card-thumbnails/`.
- Build and generation notes live in `PROJECT_SUMMARY.md`.
- The image set is large. No single file currently exceeds GitHub's common 100 MB file limit, but the full repository is heavy, so publishing may take a while.
