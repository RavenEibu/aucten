"""CLI subcommand `wayslate plan` for execution planning without mandatory SeatContext."""
from __future__ import annotations

import json
import sys
from pathlib import Path

if __package__ == "wayslate":
    import execution_plan
else:
    from .. import execution_plan


def register(commands):
    parser = commands.add_parser("plan", help="compute lowest sufficient execution plan and provenance")
    parser.add_argument("--policy", type=Path, required=True, help="ExecutionPolicy JSON path")
    parser.add_argument("--env", type=Path, required=True, help="environment capabilities JSON path")
    parser.add_argument("--task", type=Path, required=True, help="task requirements JSON path")
    parser.add_argument("--seat-context", type=Path, default=None, help="optional SeatContext JSON path")
    parser.add_argument("--json", action="store_true", dest="as_json", help="emit JSON output")
    parser.set_defaults(run=run)


def run(args):
    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    env_caps = json.loads(args.env.read_text(encoding="utf-8"))
    task_req = json.loads(args.task.read_text(encoding="utf-8"))
    seat_ctx = json.loads(args.seat_context.read_text(encoding="utf-8")) if args.seat_context else None

    result = execution_plan.plan_execution(
        policy=policy,
        env_capabilities=env_caps,
        task_requirements=task_req,
        seat_context=seat_ctx,
    )
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        if result["ok"]:
            prov = result["provenance"]
            print(
                f"PLANNED: {result['selected_layer']} via {prov['execution_backend']} "
                f"({prov['provider']}, {prov['cost_class']}) worker={prov['worker_id']}"
            )
        else:
            print(f"plan: {result['error_code']}: {'; '.join(result['errors'])}", file=sys.stderr)
    return 0 if result["ok"] else 1
