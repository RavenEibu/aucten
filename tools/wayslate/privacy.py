"""CLI registration for privacy-check."""
if __package__ == "wayslate":
    from privacy_project import configure
else:
    from ..privacy_project import configure


def register(commands):
    configure(commands.add_parser("privacy-check", help="project a protected evidence record"))
