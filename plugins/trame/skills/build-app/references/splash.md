# Splash screen, title and icon

Until the app's state arrives, the browser shows trame's page: colored rings on white, under the title "trame is built by Kitware". When the connection closes, the rings come back. `ui/splash.py` replaces both. For an app that lacks it, copy that file with its test, and adapt the imports.

| When | What shows | Set by |
|---|---|---|
| The page opens | title, icon, and the splash on the theme's background | `build_page`, in the page itself |
| The state arrives | the app, in the same `#app` element | trame; `trame__title` and `trame__favicon` must match the page's |
| The connection closes | the logo, a message and a reload link | `trame__template_error` |

The logo files are `logo.svg` and `logo-loading.svg` in `ui/assets/icons/`, placeholders in the template. To make them, use the `branding:logo` and `branding:splash-animation` skills when they are installed. For a wordmark in a font of its own, put its outlines in the splash as an inline SVG, in place of the title: no font is loaded yet.

## Why it is like this

- **The splash is in the page itself.** trame's page fetches its loader from `loading.tpl`, so it is white first, and browsers keep an old copy, as trame serves that file without cache headers.
- **The routes are added in `on_server_bind`**, which runs before trame adds its own, so these win. Serve `/` as well: trame redirects it to `/index.html`, which a browser may have cached from before the splash.
- **Behind another web server, these routes are never reached.** The `Dockerfile` runs `python -m my_app.ui.splash www/index.html` on the built page.
- **An upgrade of trame can change its page.** `build_page` then raises an error, and the test fails, rather than the rings quietly coming back.
- **The splash has the default theme**, as the app starts in it too, before `apply_stored_theme` runs. Following the system's setting would show a third state.
- **The closed screen is a Vue template without the app's stylesheet**, and Vue drops `<style>`: use inline styles, and `<img>` for the logo. It can read state, so it follows the theme. Vue templates don't have `window`, so the reload is a link with an empty `href`.
- With `reconnect` in the address, trame uses `trame__template_error_reconnect` instead.

## Check it

The splash is gone within a second on a fast machine. To see it, block the script `assets/index-*.js` in the browser's developer tools, or with Playwright's `page.route`. For the closed screen, stop the server while the page is open, in both themes; start it again and press Reload. In the image, look at the page that Apache serves.

## Installable as an app

Chrome and Edge offer to install an app whose page links a web app manifest; it needs no service worker. This is not in the template. To add it, link the manifest in `build_page`, and serve it and its icons as routes beside the page, or write them into the built page's folder for the image:

- `name`, `short_name`, `display: standalone`, `start_url` and `scope` of `./`, which also work below a path, and `background_color` and `theme_color` in the splash's background
- PNG icons of 192 and 512 pixels, both `any` and `maskable`; for Safari, also link one as `apple-touch-icon`
- the content type `application/manifest+json`

Browsers offer it only over HTTPS or on `localhost`.
