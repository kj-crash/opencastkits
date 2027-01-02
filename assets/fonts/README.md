# Bundled fonts

OpenCastKits bundles the font families used by its control surfaces and Cast
layouts so a trusted-LAN or offline installation does not depend on Google
Fonts being reachable.

The following families are distributed under the SIL Open Font License 1.1;
the matching `OFL-<family>.txt` files are included:

- Anton, Bangers, Bebas Neue, Cinzel, Lato, Libre Baskerville, Merriweather,
  Montserrat, Orbitron, Oswald, Playfair Display, Raleway, Righteous, and
  Space Grotesk.

Roboto is distributed under the Apache License 2.0; see
`LICENSE-roboto-apache.txt`.

The font files came from the Google Fonts repository and are loaded through
[`google-fonts.css`](google-fonts.css). System fallbacks remain in the existing
CSS stacks.
