"""Flag-driven onboarding."""
import argparse
from pathlib import Path

from onboarding import STAGES, onboard


def register(commands):
    p = commands.add_parser("onboard", help="start or resume project onboarding")
    p.add_argument("repo", type=Path)
    p.add_argument("--stop-at", choices=STAGES)
    p.add_argument("--private-state", action=argparse.BooleanOptionalAction)
    p.add_argument("--provider", choices=("github", "gitlab"))
    p.add_argument("--generation")
    for fields in STAGES.values():
        for field in fields:
            choices = ("INDIVIDUAL_WORK", "GIT_REVIEWED_TEAM") if field == "mode" else None
            p.add_argument("--" + field.replace("_", "-"), choices=choices)
    p.set_defaults(run=run)


def run(args):
    values = {k: v for k, v in vars(args).items() if k not in {"repo", "run", "stop_at"}}
    stage = onboard(args.repo, values, args.stop_at)
    print(stage)
    return 0
