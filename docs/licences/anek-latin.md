# Anek Latin (font): licence record

- **Font:** Anek Latin, by The Anek Project Authors (https://github.com/EkType/Anek). "Copyright 2021 The Anek Project Authors".
- **Licence:** SIL Open Font License 1.1. The full text is kept beside each copy of the font: `site/public/fonts/OFL.txt` and `site/src/cards/fonts/OFL.txt`. The copyright line names no Reserved Font Name, so converted copies may keep the name "Anek Latin".
- **Where it is used:**
  - the site's web font, `site/public/fonts/anek-latin.woff2`: variable, wght 400–700 and wdth 75–100; SHA-256 `946ff86faff3397a6e1193a39084570e0bad8a9fffc3c500c17eb42dea9ddd35`; copied from `site/prototype/options/fonts/`;
  - the build-time share cards, `site/src/cards/fonts/anek-latin-{regular,medium,semibold,bold,bold-condensed}.ttf`.
- **Conversion (2026-12-23):** resvg reads TTF and not WOFF2, and resvg-js 2.6.2 ignores variable-font axes. So the woff2 above was decompressed and cut into five static instances with fontTools 4.69.1. This was a one-off `uvx` run; fontTools is not a project dependency. The commands are in `site/src/cards/fonts/README.md`.
  - The instances are 400, 500, 600 and 700 at width 100, plus 700 at width 75.
  - Names were updated with `--update-name-table`.
  - Glyphs and outlines are otherwise unchanged.
- **Conditions we apply:**
  - The OFL text goes with every copy.
  - The font is not sold on its own.
  - It is used only to draw the site and its images, which the OFL allows. Embedding the font in images and documents does not put those works under the OFL.
- **Network:** nothing is fetched at build or run time. The site self-hosts the woff2, and the cards read the TTFs from disk.
