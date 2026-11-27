"""HX1 smoke: never evaluates and never returns (hard-kill path)."""


def search(ctx):
    x = 0
    while True:
        x += 1
