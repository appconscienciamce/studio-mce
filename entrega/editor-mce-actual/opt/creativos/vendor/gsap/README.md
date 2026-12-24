# GSAP (vendored)

- Name: GSAP (GreenSock Animation Platform), core build `dist/gsap.min.js`
- Version: 3.12.5 (pinned; the version the animated styles were written against)
- Source: npm package `gsap@3.12.5` (https://www.npmjs.com/package/gsap)
- SHA-256 of `3.12.5/gsap.min.js`: `28033e449a31ebcc396e5be8b13b63152bf03094288fb5867034321927bce087`
- License: GreenSock "Standard 'no charge' license" (https://gsap.com/standard-license). It is not an OSI license. The npm metadata carries no SPDX id.

Why it is here: the HyperFrames compositions (styles Paneles and Explicador) call `gsap.timeline()`. They used to load it from a public CDN at render time; now the generated project gets this local copy.

Those styles are OFF by default (`enable_hyperframes` in config.json) until the standard license has been reviewed for this use. See `docs/LOCAL_MODE.md`.
