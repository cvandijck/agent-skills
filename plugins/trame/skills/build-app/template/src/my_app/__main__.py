"""`my-app` or `python -m my_app`; trame adds --host, --port, --server (no browser) and more."""

from my_app.app import App


def main() -> None:
    App().server.start()


if __name__ == '__main__':
    main()
