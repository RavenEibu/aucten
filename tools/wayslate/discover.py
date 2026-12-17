"""CLI registration for discover."""
if __package__ == "wayslate":
    from bounded_discovery import configure
else:
    from ..bounded_discovery import configure


def register(commands):
    configure(commands.add_parser("discover", help="list enrollment candidates"))
