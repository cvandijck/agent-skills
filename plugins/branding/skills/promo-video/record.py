"""Records the scenes of a project's storyboard, each in an app of its own."""

import sys
from concurrent.futures import ProcessPoolExecutor

from app import prepare_page, run_app
from project import WORK_DIR_PATH
from recorder import open_page
from storyboard import SCENES

FIRST_PORT = 8300
# An app and its browser can keep more than one CPU busy.
NUM_WORKERS = 3


def record_scene(name: str) -> str | None:
    """Record a scene, and return what went wrong, if anything."""
    try:
        with (
            run_app(FIRST_PORT + list(SCENES).index(name)) as url,
            open_page(url) as page,
        ):
            try:
                prepare_page(page)
                SCENES[name](page).save()
            except Exception:
                page.screenshot(path=WORK_DIR_PATH / f'failed-{name}.png')
                raise
    except Exception as error:
        return f'FAILED {name}, see failed-{name}.png in {WORK_DIR_PATH}: {error}'
    return None


def main() -> int:
    names = sys.argv[1:] or list(SCENES)
    if unknown := set(names) - set(SCENES):
        print(f'Unknown: {", ".join(unknown)}. The scenes are {", ".join(SCENES)}')
        return 1
    with ProcessPoolExecutor(NUM_WORKERS) as pool:
        failures = [failure for failure in pool.map(record_scene, names) if failure]
    print('\n'.join(failures), end='')
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
