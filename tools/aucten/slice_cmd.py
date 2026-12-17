"""CLI registration for deterministic capsule slicing (`aucten slice`)."""
if __package__ == "aucten":
    from context_slice import configure
else:
    from ..context_slice import configure


def register(commands):
    configure(commands.add_parser("slice", help="outline or extract exact literal sections from long capsules"))
