#!/usr/bin/env python3
"""Check single-checkout, provider identity and contributor branch ownership."""

import sys

from forge import Forge, commit_id
from single_checkout import require_single_checkout
from team_common import Blocked, argument_parser, git, load_config, report


def verify_live_context(root, config, forge):
    require_single_checkout(root)
    fetch = git(root, "remote", "get-url", "--all", config.remote).splitlines()
    push = git(root, "remote", "get-url", "--push", "--all", config.remote).splitlines()
    if fetch != [config.fetch_url] or push != [config.push_url]:
        raise Blocked("Effective Git fetch or push URL does not match the configured remote.")
    login, project_id = forge.contributor()
    own_branch = config.own_branch(login)
    if git(root, "symbolic-ref", "HEAD").strip() != "refs/heads/" + own_branch:
        raise Blocked(f"Check out the authenticated user's branch {own_branch}.")
    return {"decision": "ALLOW", "login": login, "branch": own_branch, "project_id": project_id}


def authorize_push(root, config, context, name, url, lines):
    if name != config.remote or url != config.push_url:
        raise Blocked("Push must use the configured remote and its verified push URL.")
    rows = lines.splitlines()
    if len(rows) != 1 or len(rows[0].split()) != 4:
        raise Blocked("Push must update exactly one ref using Git's pre-push input.")
    local_ref, new, remote_ref, old = rows[0].split()
    own_ref = "refs/heads/" + context["branch"]
    if local_ref != own_ref or remote_ref != own_ref:
        raise Blocked("Push must update the authenticated user's branch.")
    if not commit_id(new) or len(old) != len(new) or not (commit_id(old) or set(old) == {"0"}):
        raise Blocked("Push contains an invalid commit or attempts to delete a branch.")
    if git(root, "rev-parse", "--verify", own_ref).strip() != new:
        raise Blocked("The local branch moved. Recheck before pushing.")
    if old.strip("0"):
        try:
            git(root, "merge-base", "--is-ancestor", old, new)
        except Blocked as exc:
            raise Blocked("Push must advance the remote branch by fast-forward. Verify the old tip locally.") from exc
    return new


def main():
    parser = argument_parser(__doc__)
    parser.add_argument("--action", choices=("startup", "commit", "push"), required=True)
    parser.add_argument("--remote-name")
    parser.add_argument("--remote-url")
    args = parser.parse_args()

    def run():
        config = load_config(args.root, args.config)
        context = verify_live_context(args.root, config, Forge(config))
        if args.action == "push":
            authorize_push(args.root, config, context, args.remote_name, args.remote_url, sys.stdin.read())
        return context

    return report(run)


if __name__ == "__main__":
    raise SystemExit(main())
