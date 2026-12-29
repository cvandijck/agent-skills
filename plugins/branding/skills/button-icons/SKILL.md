---
name: button-icons
description: Choose, copy or draw the icons on an app's buttons, toggles, menus and rows, so that they read as one set. Brings a ready icon set for technical and 3D apps, in outline and solid. Use when an app needs icons, when an icon is unclear or used twice, or when the icon set lacks one. For the app's own logo and tab icon, use branding:logo.
---

# Button icons

An app has one icon set, and every icon looks as if it came from it. Pick from the set where you can; draw one only for what it lacks. The scripts here use [Material Design Icons](https://pictogrammers.com/library/mdi/) (MDI), which Vuetify brings; in an app with another set, keep that set and follow the same steps.

## Start from the ready set

`icon-set/` has some 70 icons for technical and 3D apps, one per meaning: views, projection, edges, kinds of parts, editing, files, messages. Apps that use it stay consistent with each other. Look at `icon-set/sheet.png` for all of them and `icon-set/sheet-in-place.png` for how they look in toolbars and rows.

1. **Pick one style per app**: outline or solid. Icons where a fill has a meaning, such as the cube face you will look at, and icons made only of lines are the same in both. Outline makes those fills stand out most; solid is heavier and reads well at small sizes. The owner chooses, from the sheets. An app that has a style keeps it.
2. **See the names**: `uv run icon_set.py list` gives the meaning of each icon and its name in both styles.
3. **Copy the set's own drawings** to the app's assets: `uv run icon_set.py copy outline <folder>`. Their file names are the same in both styles. The `mdi-` icons come with Vuetify; for an app without them, add `--with-mdi`. Keep only the files that the app uses.
4. **Put them on the buttons** as under "Put it on the button" below.

The view icons show X on the left and Y on the right, as an isometric view from the (+, +, +) corner does, with Z up. Give the app that isometric view, or swap the two files.

When the app needs an icon that the set lacks, follow the steps below. When other apps would need it too, offer the owner to add it to the set: its SVGs in `icon-set/svg/`, a line in `icon-set/icons.json`, and `uv run icon_set.py sheets`.

## 1. Know what the icon has to say

List the icons that the app has, with what each means, from its code. Then, for the new control:

- **An action** shows what a press does or gives: a camera saves a screenshot, a cube with one face filled shows the side you will look at.
- **An on/off toggle** keeps one icon for the thing it switches. The accent color shows that it is on, and the label says what the next press does. An icon that swaps can be read as "this is so now" and as "press for this". The eye for visibility is the exception that people know.
- **A switch between two equals**, such as flat and smooth shading, has no "off". There the icon shows the current one: one drawing of both halves, with the current half filled.
- **A button that sets a color** is a swatch filled with that color, the largest patch that fits, with a thin outline in the gray of the other icons so that white and black stay visible. It is empty when the things below it have different colors.
- **A row or a kind of thing** shows what it is. Keep these apart from the icons for actions.

One meaning has one icon in the whole app, and one icon one meaning. Reuse an icon where the same thing shows in another place.

Prefer a word on the button when no icon says it at a glance: abstract actions, and actions that people rarely use.

## 2. Look in the set

`uv run icons.py search <word> ...`, with the script in this skill's folder, searches names, aliases and tags. Try the action, the object and the everyday picture of it: `duplicate`, `copy`, `layers`. Take names from its output, as a name from memory may not exist, and an unknown name shows nothing, without an error.

Take the `-outline` version where there is one, unless the app uses filled icons. Then compare two or three candidates with the icons that will stand beside them:

`uv run icons.py sheet <out.png> mdi-eye-outline mdi-magnify <own.svg>`

Look at the 16 and 20 pixel columns first:

- Does it say the right thing without its label? Name what else it could mean.
- Is it easy to tell from its neighbors? Two half-filled circles in one row are not.
- Is it as heavy and as large as the rest?

Decide yourself. Show the owner the sheet when an icon stands for something central to the app, or when none is clearly right.

## 3. Draw what the set lacks

Every field has things that no general set shows: a view along an axis, a kind of data, a way of drawing. `example/slice.svg` is one. Draw it as an SVG that could be part of the set:

- a grid of 24 by 24, with the drawing within 2 units of the edge, and lines 2 thick
- two or three simple shapes; whatever closes up at 16 pixels goes
- start from the set's own shape when the icon varies on one, such as its axes with one plane filled, and name the source and its license in a comment
- one color, as the app fills it with the text color or the accent; opacity of 0.35 to 0.5 gives a second tone, for context or for what goes away
- a comment at the top that says what it shows

A family, such as views along X, Y and Z, shares one drawing in which one part changes.

Put it on the sheet between icons of the set, and adjust until it doesn't stand out. Try several drawings when the idea is new, and let the owner pick.

## 4. Put it on the button

- **Fill it with the text color through a CSS mask**, so it follows the theme and the button's states. An `<img>` keeps its own colors.
- **Give the button a tooltip and the same text as its accessible name.** On a touch screen there is no tooltip, so a control that only an icon explains needs a clear one.
- **Mark a toggle** with `aria-pressed`, and let that set the accent color.
- **One size per place**, such as 16 pixels in panels and 20 in toolbars, within a button of at least 28.

In a trame app, "Icons" in `references/layout-and-styling.md` of the `trame:build-app` skill has the code.

Look at the button in the app, in dark and light, at rest and on. When the project has design docs, add the icon and its meaning there.
