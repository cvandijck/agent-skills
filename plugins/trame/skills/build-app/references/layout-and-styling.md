# Layout and styling

## The page

`AppLayout` subclasses `VAppLayout`, which starts empty. `SinglePageLayout` and its kind are quicker for a demo, but bring a toolbar and footer to undo.

- **Title bar**: what belongs to the whole app.
- **Drawer**: the controls, in tabs when there are many. The drawer stands still and each panel scrolls.
- **Main**: the view, with its tools in a column beside it, so they never cover it.

Vuetify places bars and drawers in the order they are created: one that comes first gets the full width or height.

Below a breakpoint, a drawer lies over the page and closes at a press outside it. `mobile_breakpoint` moves that point; Vuetify's own is 1280 pixels, which many laptop windows are under.

## Components or CSS

| Question | Goes in |
|---|---|
| Which controls are there, and what do they do? | the component (Python) |
| Does it look different by state? | a class bound to state in the component, its look in CSS |
| Colors, sizes, spacing, type | CSS |
| Is a piece used twice? | a component of its own, such as `ActionButton` |

- Use Vuetify for controls, and `html.Div` with classes for arrangement and text. `VCard`, `VRow` and `VCol` bring looks and spacing of their own.
- Classes are named `block__element`, such as `labeled-slider__header`. Avoid inline `style=`, except for values that follow state.
- A toggle keeps one icon and is highlighted when on; its label says what the next press does.
- A message about something no longer in view goes in a snackbar. A failure that the user can retry shows where they started it.
- An icon button has a tooltip and the same text as `aria-label`: `ActionButton` does both.

## CSS

- One file per part of the page, imported in `app.css`; what parts share is in `base.css`. `style.py` puts them in the page, so no file needs serving.
- Sizes and derived colors are tokens in `variables.css`, used as `var(--...)`.
- Vuetify's theme colors, `--v-theme-*`, exist on the themed elements and not on `:root`. A token made from them on `:root` is empty.
- Win from Vuetify's rules with a more specific selector, such as `.action-btn.v-btn.v-btn--icon`, rather than `!important`.

## Icons

Vuetify brings Material Design Icons: `VIcon('mdi-magnify')`. A name that it lacks shows nothing, without an error. To choose or draw icons, use the `branding:button-icons` skill when it is installed.

`VIcon` puts any other name on its element as CSS classes, so an SVG of your own works wherever an icon name does: `ActionButton(icon='own-icon own-icon--slice', ...)`. Fill it through a mask, so that it takes the button's color:

```css
.v-icon.own-icon {
    width: 1em;
    height: 1em;
    background: currentColor;
    mask: var(--icon) center / contain no-repeat;
}
```

Add a rule per icon to the page's stylesheet, made in `style.py` from the files in `ui/assets/icons/`:

```python
def build_icon_css(name: str) -> str:
    svg = (ASSETS_PATH / 'icons' / f'{name}.svg').read_bytes()
    uri = 'data:image/svg+xml;base64,' + base64.b64encode(svg).decode()
    return f'.own-icon--{name} {{ --icon: url("{uri}"); }}'
```

Set the variable there, not `mask-image`: the `mask` of the shared rule would reset that, and the icon becomes a filled square. For a toggle, add `:aria-pressed="..."` to the button's `raw_attrs` and give `.action-btn[aria-pressed='true']` the accent.

## Themes

`ui/themes.py` holds the palettes, as Vuetify, the CSS and the 3D view need the same colors. The browser owns the theme (`ui/theme_storage.py`): it keeps the choice in `localStorage`, applies it when the page opens, and mirrors it into `is_dark_theme`, which the server follows for the view's background. Were the server to own it, page and view would disagree after a reload. Keep other choices of one browser, such as panel sizes, the same way.

## A look to start from

Flat and calm, and free to change: hairlines and space between parts rather than shadows and cards, one accent color that means "selected" or "on", small muted section labels, and numbers in a monospace font.

## Small screens

Prefer CSS media or container queries over other widgets for phones. Check that nothing scrolls sideways at 360 pixels, and use `dvh` rather than `vh` for heights, as a phone's browser bars take part of `vh`.
