#!/usr/bin/env python3
"""Deterministic project/task router for Wayslate.

Reads CONTEXT.toml and returns the smallest registered startup/routing surface for
an explicit project or a natural-language query. It performs no network access,
no external repository discovery and no runtime inspection.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
TASK_ID_RE = re.compile(r"(?<!\d)#?(\d{4,})(?!\d)")
DATED_NAME_RE = re.compile(r"(?:19|20)\d{2}-\d{2}-\d{2}")
CANONICAL_TASK_KEYS = {"task", "title", "status", "snapshot"}
KIND_RANK = {"label": 1, "alias": 2, "source": 3, "project_id": 4}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = value.casefold()
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


def phrase_present(query: str, phrase: str) -> bool:
    q = f" {normalize(query)} "
    p = normalize(phrase)
    return bool(p) and f" {p} " in q


def load_registry(root: Path = ROOT) -> dict[str, Any]:
    registry_path = root / "CONTEXT.toml"
    try:
        return tomllib.loads(registry_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise RuntimeError(f"cannot read {registry_path}: {exc}") from exc


def source_hints(registry: dict[str, Any]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for source in registry.get("sources", []):
        if not isinstance(source, dict):
            continue
        project = source.get("project")
        repository = source.get("repository")
        if not isinstance(project, str) or not isinstance(repository, str):
            continue
        hints = out.setdefault(project, [])
        hints.append(repository)
        hints.append(repository.rsplit("/", 1)[-1])
    return out


def project_hints(project_id: str, meta: dict[str, Any], source_map: dict[str, list[str]]) -> list[tuple[str, int, str]]:
    hints: list[tuple[str, int, str]] = [(project_id, 100, "project_id")]

    label = meta.get("label")
    if isinstance(label, str) and label.strip():
        hints.append((label, 70, "label"))

    aliases = meta.get("aliases", [])
    if isinstance(aliases, list):
        for alias in aliases:
            if isinstance(alias, str) and alias.strip():
                hints.append((alias, 85, "alias"))

    for source in source_map.get(project_id, []):
        hints.append((source, 95, "source"))

    return hints


def score_query(query: str, project_id: str, meta: dict[str, Any], source_map: dict[str, list[str]]) -> tuple[int, list[dict[str, Any]]]:
    matched: list[dict[str, Any]] = []
    best = 0
    for phrase, base, kind in project_hints(project_id, meta, source_map):
        if not phrase_present(query, phrase):
            continue
        normalized = normalize(phrase)
        score = base + min(len(normalized), 40) + 5 * len(normalized.split())
        matched.append({"kind": kind, "phrase": phrase, "score": score})
        best = max(best, score)
    return best, sorted(matched, key=lambda x: (-x["score"], x["phrase"]))


def frontmatter(path: Path) -> dict[str, str]:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return {}
    if not lines or lines[0].strip() != "---":
        return {}
    data: dict[str, str] = {}
    for line in lines[1:40]:
        if line.strip() == "---":
            return data
        if not line.strip() or line.lstrip().startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip("\"'")
    return {}


def truthy(value: str | None) -> bool:
    return normalize(value or "") in {"true", "yes", "1"}


def choose_task_context(exact: list[tuple[Path, dict[str, str]]], task_id: str) -> list[Path]:
    if not exact:
        return []

    explicitly_canonical = [
        path for path, meta_block in exact
        if truthy(meta_block.get("canonical"))
    ]
    if explicitly_canonical:
        return explicitly_canonical

    complete = [
        (path, meta_block)
        for path, meta_block in exact
        if CANONICAL_TASK_KEYS.issubset(meta_block)
        and normalize(meta_block.get("task", "")) == task_id
    ]
    pool = complete if complete else exact

    undated = [path for path, _ in pool if not DATED_NAME_RE.search(path.name)]
    if len(undated) == 1:
        return undated
    if undated:
        return undated
    return [path for path, _ in pool]


def task_matches(meta: dict[str, Any], query: str, *, root: Path = ROOT) -> list[str]:
    ids = sorted(set(TASK_ID_RE.findall(query)))
    task_glob = meta.get("task_glob")
    if not isinstance(task_glob, str) or not task_glob:
        return []

    candidates = [p for p in root.glob(task_glob) if p.is_file()]
    if not candidates:
        return []
    parsed = [(path, frontmatter(path)) for path in candidates]
    matches: list[str] = []

    matched_task_keys: set[str] = set()
    for path, meta_block in parsed:
        raw_task = meta_block.get("task", "").strip()
        norm_task = normalize(raw_task)
        if not norm_task:
            continue
        if norm_task in ids:
            matched_task_keys.add(norm_task)
        elif len(norm_task) >= 3 and phrase_present(query, raw_task):
            matched_task_keys.add(norm_task)

    for task_id in sorted(matched_task_keys | set(ids)):
        frontmatter_exact: list[tuple[Path, dict[str, str]]] = []
        filename_fallback: list[tuple[Path, dict[str, str]]] = []

        for path, meta_block in parsed:
            task_value = normalize(meta_block.get("task", ""))
            if task_value == task_id:
                frontmatter_exact.append((path, meta_block))
                continue

            # Filename fallback is only for legacy numeric task files that do not
            # declare task identity in frontmatter. This prevents dates/SHAs/numbers
            # embedded in filenames from being misclassified as ticket IDs.
            if task_id in ids and "task" not in meta_block and path.name.startswith(f"{task_id}-"):
                filename_fallback.append((path, meta_block))

        exact = frontmatter_exact if frontmatter_exact else filename_fallback
        for path in choose_task_context(exact, task_id):
            rel = str(path.relative_to(root))
            if rel not in matches:
                matches.append(rel)
    return sorted(matches)


def _projects_map(registry: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], bool] | None:
    """Support both table `[projects.<id>]` and compact list `[[projects]]` formats."""
    projects = registry.get("projects")
    if isinstance(projects, dict):
        return projects, False
    if isinstance(projects, list):
        mapped: dict[str, dict[str, Any]] = {}
        for item in projects:
            if not isinstance(item, dict):
                continue
            pid = item.get("id")
            if isinstance(pid, str) and pid.strip():
                mapped[pid] = item
        return mapped, True
    return None


def resolve_project(
    registry: dict[str, Any], query: str, *, root: Path = ROOT
) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
    parsed = _projects_map(registry)
    if parsed is None:
        raise RuntimeError("CONTEXT.toml has no [projects] registry")
    projects, _ = parsed

    sources = source_hints(registry)
    candidates: list[dict[str, Any]] = []
    for project_id, meta in projects.items():
        if not isinstance(meta, dict):
            continue
        score, matches = score_query(query, project_id, meta, sources)
        exact_tasks = task_matches(meta, query, root=root)
        if not score and not exact_tasks:
            continue
        best_kind_rank = max((KIND_RANK.get(match["kind"], 0) for match in matches), default=0)
        candidates.append({
            "project_id": project_id,
            "meta": meta,
            "matches": matches,
            "score": score,
            "kind_rank": best_kind_rank,
            "task_matches": exact_tasks,
            "task_rank": 1 if exact_tasks else 0,
        })

    if not candidates:
        raise LookupError("UNKNOWN: query did not match a registered project id, label, alias, source or exact task")

    best_task_rank = max(candidate["task_rank"] for candidate in candidates)
    task_candidates = [candidate for candidate in candidates if candidate["task_rank"] == best_task_rank]
    if best_task_rank:
        if len(task_candidates) > 1:
            names = ", ".join(sorted(candidate["project_id"] for candidate in task_candidates))
            raise LookupError(f"AMBIGUOUS: exact task id exists in multiple projects: {names}")
        chosen = task_candidates[0]
        return chosen["project_id"], chosen["meta"], chosen["matches"]

    best_kind_rank = max(candidate["kind_rank"] for candidate in candidates)
    strong = [candidate for candidate in candidates if candidate["kind_rank"] == best_kind_rank]
    if len(strong) > 1:
        names = ", ".join(sorted(candidate["project_id"] for candidate in strong))
        raise LookupError(f"AMBIGUOUS: request names multiple equally authoritative projects: {names}")

    chosen = strong[0]
    return chosen["project_id"], chosen["meta"], chosen["matches"]


def explicit_project(registry: dict[str, Any], project_id: str) -> tuple[str, dict[str, Any], list[dict[str, Any]]]:
    parsed = _projects_map(registry)
    if parsed is None or project_id not in parsed[0]:
        raise LookupError(f"UNKNOWN: project {project_id!r} is not registered")
    meta = parsed[0][project_id]
    if not isinstance(meta, dict):
        raise RuntimeError(f"invalid registry shape for project {project_id}")
    return project_id, meta, [{"kind": "explicit", "phrase": project_id, "score": 999}]


def project_sources(registry: dict[str, Any], project_id: str) -> list[dict[str, Any]]:
    return [
        source
        for source in registry.get("sources", [])
        if isinstance(source, dict) and source.get("project") == project_id
    ]


def result_for(
    registry: dict[str, Any], project_id: str, meta: dict[str, Any],
    matches: list[dict[str, Any]], query: str, *, root: Path = ROOT,
) -> dict[str, Any]:
    routes = meta.get("routes", {}) if isinstance(meta.get("routes", {}), dict) else {}
    startup = meta.get("startup", []) if isinstance(meta.get("startup", []), list) else []
    if not startup:
        startup = [meta[k] for k in ("readme", "context") if isinstance(meta.get(k), str) and meta[k]]
    return {
        "status": "RESOLVED",
        "project": project_id,
        "label": meta.get("label"),
        "project_status": meta.get("status"),
        "matched_by": matches,
        "startup": startup,
        "task_matches": task_matches(meta, query, root=root),
        "routes": routes,
        "sources": project_sources(registry, project_id),
        "routing_contract": registry.get("routing", "DISCOVERY_ROUTING.md"),
    }


def check_registry(registry: dict[str, Any], *, root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    parsed = _projects_map(registry)
    if parsed is None:
        return ["missing [projects] registry"]
    projects, is_compact = parsed

    if is_compact:
        if not projects:
            return ["[[projects]] must declare at least one project with an id"]
        for project_id, meta in projects.items():
            for field in ("readme", "context"):
                rel = meta.get(field)
                if isinstance(rel, str) and rel and not (root / rel).exists():
                    errors.append(f"missing {field} target for project {project_id}: {rel}")
            routes = meta.get("routes", {})
            if isinstance(routes, dict):
                for route_name, rel in routes.items():
                    if isinstance(rel, str) and not (root / rel).exists():
                        errors.append(f"missing route target projects.{project_id}.routes.{route_name}: {rel}")
        return errors

    routing = registry.get("routing")
    if not isinstance(routing, str) or not routing:
        errors.append("top-level routing path is missing")
    elif not (root / routing).is_file():
        errors.append(f"routing target does not exist: {routing}")

    route_helper = registry.get("route_helper")
    if not isinstance(route_helper, str) or not route_helper:
        errors.append("top-level route_helper path is missing")
    elif not (root / route_helper).is_file():
        errors.append(f"route_helper target does not exist: {route_helper}")

    alias_owner: dict[str, str] = {}
    for project_id, meta in projects.items():
        if not isinstance(meta, dict):
            errors.append(f"projects.{project_id} is not a table")
            continue
        aliases = meta.get("aliases", [])
        if not isinstance(aliases, list) or not aliases:
            errors.append(f"projects.{project_id}.aliases must be a non-empty array")
            continue
        for alias in aliases:
            if not isinstance(alias, str) or not normalize(alias):
                errors.append(f"projects.{project_id}.aliases contains an invalid value")
                continue
            key = normalize(alias)
            previous = alias_owner.get(key)
            if previous is not None and previous != project_id:
                errors.append(f"duplicate alias {alias!r}: {previous} and {project_id}")
            alias_owner[key] = project_id

        routes = meta.get("routes", {})
        if isinstance(routes, dict):
            for route_name, rel in routes.items():
                if isinstance(rel, str) and not (root / rel).exists():
                    errors.append(f"missing route target projects.{project_id}.routes.{route_name}: {rel}")

    return errors


def print_human(result: dict[str, Any]) -> None:
    print(f"PROJECT={result['project']}")
    print(f"LABEL={result.get('label') or ''}")
    print(f"STATUS={result.get('project_status') or ''}")
    if result["task_matches"]:
        print("TASK=" + ";".join(result["task_matches"]))
    print("STARTUP=" + ";".join(result["startup"]))
    print("ROUTING_CONTRACT=" + str(result["routing_contract"]))
    for name, path in sorted(result["routes"].items()):
        print(f"ROUTE_{name.upper()}={path}")
    for source in result["sources"]:
        sid = source.get("id", "source")
        repository = source.get("repository", "")
        canonical = source.get("canonical")
        suffix = " canonical" if canonical is True else ""
        print(f"SOURCE_{str(sid).upper().replace('-', '_')}={repository}{suffix}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="workspace containing CONTEXT.toml")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--query", help="natural-language request to route")
    group.add_argument("--project", help="explicit registered project id")
    parser.add_argument("--check", action="store_true", help="validate routing metadata and exit")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()

    try:
        registry = load_registry(args.root)
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if args.check:
        errors = check_registry(registry, root=args.root)
        if args.json:
            print(json.dumps({"status": "PASS" if not errors else "FAIL", "errors": errors}, indent=2))
        elif errors:
            print("ROUTING_CHECK=FAIL")
            for error in errors:
                print(f"ERROR: {error}")
        else:
            print("ROUTING_CHECK=PASS")
        return 0 if not errors else 1

    if not args.query and not args.project:
        parser.error("one of --query, --project or --check is required")

    query = args.query or args.project or ""
    try:
        if args.project:
            project_id, meta, matches = explicit_project(registry, args.project)
        else:
            project_id, meta, matches = resolve_project(registry, query, root=args.root)
        result = result_for(registry, project_id, meta, matches, query, root=args.root)
    except (LookupError, RuntimeError) as exc:
        if args.json:
            print(json.dumps({"status": "UNRESOLVED", "error": str(exc)}, indent=2))
        else:
            print(str(exc), file=sys.stderr)
        return 3

    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print_human(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
