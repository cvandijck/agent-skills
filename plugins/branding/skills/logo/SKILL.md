---
name: logo
description: Design the logo of an app or project, and draw every file it needs from one script - mark, wordmark, browser tab icon, app icons, README logo. Use to explore logo directions or accent colors, to change a logo, or to add an icon file that is missing.
---

# Logo

A logo starts as rounds of mocks that the owner reacts to, and ends as a script in the project that draws every file. With the script, a change of shape or color reaches all files at once, and the loading animation can take the logo apart.

For a project that has a logo, find how its files are made first, and change that. Only a question of color or a missing file skips to step 3.

## 1. Find what the logo is about

Collect, from the project and the owner:

- **The subject**: what the name refers to, what the app does, and the shapes it works with. The strongest marks join two of these, such as an animal from the name drawn in the triangles of the meshes that the app shows.
- **The neighbors**: the owner's other apps, and the known tools that share its browser window. The logo has to differ from them in shape, and preferably in color.
- **Where it shows**: browser tab, title bar, splash screen, README, installed app; on dark and light.

## 2. Design in rounds

**First round: four or five directions that differ in idea**, not in detail: another subject, another way of drawing, another color. Give each a name and one sentence on why it fits, so the owner can react to it in words. **Later rounds: about three variants** of what the owner responded to. Owners often mix, such as the idea of one in the color of another.

Draw each as SVG on a 64 by 64 grid, from few flat shapes. Then judge them yourself before showing any:

1. Make a sheet: `uv run sheet.py <out.png> <logo.svg> ...`, with the script in this skill's folder. Include the neighbors' logos.
2. **At 16 pixels**, can you still tell what it is? Leave out detail, or draw a simpler version for small sizes.
3. **What else could it be?** Look at it as someone who doesn't know the subject: an insect that reads as a chicken, a face that becomes a heart in pink, nodes and wires that look like Git's fork icon. Say so to the owner when a direction has this risk, or drop it.
4. **Is the accent free?** Red and orange-red read as an error in an app.

Show the owner one image that compares the directions, readable on a phone, and one per direction in its setting: a mock of the app with the logo in the title bar, in dark and light. Recommend one. Read the reaction for its reason: "too literal", "fresh" and "nothing to do with the tool" each point at a different change.

Done when the owner has picked a mark, a color and, if there is one, the lettering of the name. Record the choice, and why others were dropped, in the project's design docs or the issue.

## 3. Draw it with a script

Copy `example/generate_logo.py` to the project's scripts and replace the mark, the constants and the file names. It runs as it is: `uv run generate_logo.py <folder>`.

- **Describe the mark as parts**, in the order in which they should appear, since the loading animation reveals them one by one.
- **Compute the shapes** when they follow a rule, such as a spiral, a grid or a rotation. That keeps proportions right when one number changes.
- **Take every shade from the accent with one rule**, as `compute_shade` does: a part says how much lighter and less saturated it is. A new accent then brings its own logo.
- **Cut-outs are holes, not background color**: use an SVG mask, so the logo works on any background.
- **Draw the name as outlines** from a font file, so that no page needs the font. Check that its license allows this, and keep the license next to the file.

| File | For | Watch out |
|---|---|---|
| `logo.svg` | browser tab, title bar | a mark in one color can also be a CSS mask filled with the theme's accent |
| `logo-loading.svg` | splash screen | see the `branding:splash-animation` skill |
| `wordmark.svg` | the name beside or below the mark | `currentColor` works only when the SVG is inline in the page; in an `<img>` it is black |
| `lockup-light.svg`, `lockup-dark.svg` | README | `<picture>` with `prefers-color-scheme` picks the one for GitHub's theme |
| `logo-192.png`, `logo-512.png` | installed app | transparent |
| `logo-maskable-192.png`, `-512.png` | installed app, cropped by the system | filled square, the mark within 40% of the size from the center |

Leave out the files that nothing uses. When users can choose the accent in the app, build the logo at runtime from the same function instead of storing a file per color, and let the browser tab's icon follow.

Commit the generated files with the script, and let a test or CI run it with `--check`, so that nobody edits an SVG by hand. `--check` leaves out the PNGs, as another version of the renderer writes other bytes: generate those again whenever the mark changes.

## 4. Put it in the app

Set the browser tab's icon and title, the title bar and the README, and look at each in dark and light. In a trame app, the `trame:build-app` skill says where these go. Then offer the loading animation, if the app has a splash screen or a slow start.
