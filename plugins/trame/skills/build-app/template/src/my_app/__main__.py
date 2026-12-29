"""`my-app` or `python -m my_app`; trame adds --host, --port, --server (no browser) and more."""

import logging

from my_app.app import App


def main() -> None:
    # Others from WARNING up: trame logs every widget at INFO
    logging.basicConfig(format='%(asctime)s %(levelname)s %(name)s: %(message)s')
    logging.getLogger('my_app').setLevel(logging.INFO)
    App().server.start()


if __name__ == '__main__':
    main()
