"""Install a local layout with Geometry Dash closed. Never launch the app or send input."""

import argparse

from layout_safe import audit, closed, install


def update(label):
    closed()
    install(label)
    audit()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label", help="Local build label, for example OG15")
    update(parser.parse_args().label)
