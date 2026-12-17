"""CLI registration for deterministic capsule slicing (`wayslate slice`)."""
if __package__ == "wayslate":
    from context_slice import configure
else:
    from ..context_slice import configure


def register(commands):
    configure(commands.add_parser("slice", help="outline or extract exact literal sections from long capsules"))
