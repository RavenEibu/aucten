#!/usr/bin/env python3
"""Preview and create drafts, and verify exact-commit human review evidence."""

from cooperative_branch_guard import verify_live_context
from forge import Forge, commit_id, object_id
from team_common import Blocked, argument_parser, git, load_config, report


def snapshot(forge, source):
    target = forge.config.target_branch
    return {"source": source, "target": target, "head": forge.branch_head(source),
            "base": forge.branch_head(target)}


def request_snapshot(forge, project_id, number):
    request = forge.read_request(number)
    config = forge.config
    if forge.github:
        head, base = request.get("head"), request.get("base")
        if not isinstance(head, dict) or not isinstance(base, dict):
            raise Blocked("Provider request refs are missing.")
        repos = [side.get("repo") for side in (head, base)]
        bound = all(isinstance(repo, dict) and repo.get("id") == project_id for repo in repos)
        contributor = forge.human_login(request.get("user"))
        source, target, sha = head.get("ref"), base.get("ref"), head.get("sha")
        opened = request.get("state") == "open" and request.get("number") == number
    else:
        bound = request.get("source_project_id") == request.get("target_project_id") == project_id
        contributor = forge.human_login(request.get("author"))
        source, target, sha = request.get("source_branch"), request.get("target_branch"), request.get("sha")
        opened = request.get("state") == "opened" and request.get("iid") == number
    if not bound or not opened or source != config.own_branch(contributor) or target != config.target_branch:
        raise Blocked("Request must be open with its author's branch and the configured target in this repository.")
    live = snapshot(forge, source)
    if live["head"] != sha:
        raise Blocked("The request head does not match the live source branch.")
    return live, contributor, request.get("draft") is True


def draft(root, forge, context, title, body, expected=None):
    if not title.strip() or not body.strip():
        raise Blocked("Provide a title and description for the draft.")
    refs = snapshot(forge, context["branch"])
    if git(root, "rev-parse", "--verify", "HEAD").strip() != refs["head"]:
        raise Blocked("Publish the current contributor head before preparing the draft.")
    if refs["head"] == refs["base"]:
        raise Blocked("The contributor and target branch point to the same commit.")
    if expected is None:
        return {"decision": "PREVIEW", **refs}
    if expected != (refs["head"], refs["base"]):
        raise Blocked("Source or target moved since preview. Review the new commits.")
    response = forge.create_draft(refs["source"], title, body)
    number = response.get("number" if forge.github else "iid")
    if not object_id(number):
        raise Blocked("Draft creation returned no request number. Check the provider before retrying.")
    try:
        current, contributor, is_draft = request_snapshot(forge, context["project_id"], number)
        if current != refs or contributor != context["login"] or not is_draft:
            raise Blocked("Request status or refs changed.")
    except Blocked as exc:
        raise Blocked(f"Request #{number} was created but could not be verified. Inspect it before proceeding.") from exc
    return {"decision": "DRAFT_CREATED", "request": number, **current}


def review(forge, project_id, number, comment=None):
    refs, contributor, _ = request_snapshot(forge, project_id, number)
    marker = (f"Wayslate approval for {forge.config.provider} project {project_id} request {number}\n"
              f"head {refs['source']} {refs['head']}\n"
              f"base {refs['target']} {refs['base']}")
    result = {"request": number, **refs}
    if comment is None:
        return {"decision": "REVIEW_REQUIRED", "approval_comment": marker, **result}
    reviewer, body = forge.review_comment(number, comment)
    if (reviewer.casefold() == contributor.casefold()
            or reviewer not in forge.config.reviewers or not isinstance(body, str)
            or body.replace("\r\n", "\n").strip() != marker):
        raise Blocked("Approval must come from a designated independent reviewer and name these exact commits.")
    current, current_contributor, _ = request_snapshot(forge, project_id, number)
    if (current, current_contributor) != (refs, contributor):
        raise Blocked("The request changed while its approval was being checked.")
    return {"decision": "APPROVAL_VERIFIED", "reviewer": reviewer, "comment": comment, **result}


def main():
    parser = argument_parser(__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("preview", "submit"):
        sub = commands.add_parser(name)
        sub.add_argument("--title", required=True)
        sub.add_argument("--description", required=True)
        if name == "submit":
            sub.add_argument("--head", required=True)
            sub.add_argument("--base", required=True)
    sub = commands.add_parser("review")
    sub.add_argument("request", type=int)
    sub.add_argument("--comment", type=int)
    args = parser.parse_args()

    def run():
        config = load_config(args.root, args.config)
        forge = Forge(config)
        context = verify_live_context(args.root, config, forge)
        if args.command == "review":
            if not object_id(args.request) or (args.comment is not None and not object_id(args.comment)):
                raise Blocked("Use positive provider request and comment IDs.")
            return review(forge, context["project_id"], args.request, args.comment)
        expected = None
        if args.command == "submit":
            if not commit_id(args.head) or not commit_id(args.base):
                raise Blocked("Submit requires the exact head and base commit IDs from preview.")
            expected = (args.head, args.base)
        return draft(args.root, forge, context, args.title, args.description, expected)

    return report(run)


if __name__ == "__main__":
    raise SystemExit(main())
