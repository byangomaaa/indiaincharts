# Card fonts

Licence record: `docs/licences/anek-latin.md`.

Static TrueType instances of Anek Latin (SIL Open Font License 1.1, `OFL.txt`) for the build-time share cards.
resvg reads TTF/OTF, not WOFF2, and the resvg-js version in use ignores variable-font axes, so each weight and
width the cards use is its own file. They are read from disk at build time; nothing is fetched from the network.

Made once on 2026-12-23 from the site's web font `site/public/fonts/anek-latin.woff2`
(SHA-256 `946ff86faff3397a6e1193a39084570e0bad8a9fffc3c500c17eb42dea9ddd35`; variable, wght 400–700, wdth 75–100)
with fontTools 4.69.1, a one-off tool run (not a project dependency):

```sh
uvx --from 'fonttools[woff]' fonttools ttLib.woff2 decompress anek-latin.woff2 -o anek-latin.ttf
uvx --from fonttools fonttools varLib.instancer anek-latin.ttf wght=400 wdth=100 --update-name-table -o anek-latin-regular.ttf
uvx --from fonttools fonttools varLib.instancer anek-latin.ttf wght=500 wdth=100 --update-name-table -o anek-latin-medium.ttf
uvx --from fonttools fonttools varLib.instancer anek-latin.ttf wght=600 wdth=100 --update-name-table -o anek-latin-semibold.ttf
uvx --from fonttools fonttools varLib.instancer anek-latin.ttf wght=700 wdth=100 --update-name-table -o anek-latin-bold.ttf
uvx --from fonttools fonttools varLib.instancer anek-latin.ttf wght=700 wdth=75 --update-name-table -o anek-latin-bold-condensed.ttf
```

resvg chooses a width by keyword only (`font-stretch="condensed"`), not by percentage, so the card SVG writes
`condensed` where the page SVG writes 75% or 80%; both draw with the 75% instance.
