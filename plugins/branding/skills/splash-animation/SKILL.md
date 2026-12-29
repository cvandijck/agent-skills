---
name: splash-animation
description: Animate an app's logo for its splash or loading screen, as one SVG with CSS and no script. Use to design, change or check a loading animation, or to replace a framework's default loader.
---

# Splash animation

The animation shows the logo being built, while the app loads. It is one SVG with its own CSS: at that moment the page has no scripts, styles or fonts to rely on.

It needs a logo made of parts. Without one, or when the logo is only a finished file, start with the `branding:logo` skill: its `example/generate_logo.py` draws the animation from the same parts as the logo, in `build_loading_mark`.

## 1. Choose the idea

Look for motion that is in the subject already: a shell grows chamber by chamber, a mesh triangle by triangle, a graph node by node along its wires. A spinner or a pulse around a finished logo says nothing about the app.

Mock three or four ideas with the real logo, all moving on one HTML page in the app's background color, each with a name. Let the owner pick from that page, as stills don't show timing. Done when the owner has picked one; note it in the issue or the design docs.

## 2. Build it

- **A faint copy** of the whole logo, at about 12% opacity, stays behind it. The shape then reads from the first frame, also when the app is ready after half a second.
- **Timing**: a loop of about 4 seconds. The parts appear in the first 60%, the whole logo holds until 88%, and then it fades.
- **Give each part time in proportion to its size**, or a row of small ones flashes by.
- **Parts pop in** (`step-end`). A fade per part looks restless when there are many.
- **The logo is whole without the animation**: put the hidden state in the keyframes, never in the attributes, and stop the animation under `prefers-reduced-motion: reduce`.
- **Prefix ids and class names**, such as `logo-loading-3`, since the SVG goes inline in a page and its CSS then applies to all of it.
- **Animate only opacity and transforms**, which stay smooth while the browser loads the app.

How to hide what has not appeared yet depends on the mark:

- **Separate shapes**: animate the opacity of each, as the example does.
- **One silhouette with lines cut out**: a cover per part leaves hairlines where two covers meet. Use one mask with a single "still hidden" shape at a time, each a part smaller than the one before. Lay its edges in the logo's own cut-outs, and let two steps overlap by 0.3% of the loop.

## 3. Check it

`uv run filmstrip.py <out.png> <loading.svg>`, with the script in this skill's folder, shows moments of one loop side by side, and the still for reduced motion. Look for:

- a first frame that is empty, or a part that never shows
- hairlines, and edges that don't line up with the logo
- a last frame, or a reduced-motion still, that differs from the logo

Run it on the app's light background too (`--background`). Then watch it play in the app, from the splash into the first page.

## 4. Put it on the splash screen

- The splash, the page before it and the app's first view share one background, so nothing flashes. Take the color from the theme in which the app opens, which is not always the system's.
- Where the first view also shows the logo, use the same size and place.
- Put the SVG inline in the page. A request of its own shows up late, and may come from an old cache.
- Show it only while there is something to wait for. Never keep a ready app behind it to finish a loop.
- The screen for a lost connection uses the still logo, with a message and a way to reload: movement there says that waiting helps.

For a trame app, `references/splash.md` of the `trame:build-app` skill has the working code. A promo video can open with the same animation: see the `branding:promo-video` skill.
