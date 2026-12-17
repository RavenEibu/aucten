"""Project structured JSON without rewriting immutable evidence identities."""
import argparse
import hashlib
import hmac
import json
import re
from pathlib import Path

IMMUTABLE_PROVENANCE_METADATA = {"commit", "commit_sha", "revision", "sha256", "digest",
                                 "blob", "evidence_id", "evidence_ids"}
BOUNDED_LOCATOR_METADATA = {"path", "locator", "source_path", "url", "repository"}
SENSITIVE_CONTENT = {"content", "text", "excerpt", "secret", "password", "token"}
ALREADY_SAFE_PROJECTED_PRESENTATION = {"presentation", "summary"}
CONTAINERS = {"evidence", "sources", "records", "metadata", "references"}
REDACTED = "[REDACTED]"


def project(record, registries, *, salt, scope):
    if not salt or not scope or not isinstance(record, (list, dict)):
        raise ValueError("expected structured input, private salt and scope")
    protected = set()
    for registry in registries:
        if not isinstance(registry, list) or not all(isinstance(v, str) and v for v in registry):
            raise ValueError("each registry must be an array of nonempty strings")
        protected.update(v.casefold() for v in registry)

    def unsafe(value):
        folded = value.casefold()
        return any(v in folded for v in protected)

    def identity(field, value):
        pattern = {
            "sha256": r"(?:sha256:)?[a-fA-F0-9]{64}",
            "digest": r"(?:sha256:)?[a-fA-F0-9]{64}",
            "evidence_id": r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}",
        }.get(field, r"[a-fA-F0-9]{40}(?:[a-fA-F0-9]{24})?")
        if (not isinstance(value, str) or not re.fullmatch(pattern, value)
                or value.casefold() in protected or (field == "evidence_id" and unsafe(value))):
            raise ValueError("invalid or protected provenance")
        return value

    def visit(obj):
        if isinstance(obj, list):
            return [visit(item) for item in obj]
        if not isinstance(obj, dict):
            raise ValueError("expected evidence object")
        result = {}
        for key, value in obj.items():
            if unsafe(key):
                raise ValueError("protected field name")
            if key == "evidence_ids":
                if not isinstance(value, list) or not value:
                    raise ValueError("expected evidence identifiers")
                result[key] = [identity("evidence_id", item) for item in value]
            elif key in IMMUTABLE_PROVENANCE_METADATA:
                result[key] = identity(key, value)
            elif key in BOUNDED_LOCATOR_METADATA:
                if not isinstance(value, str) or not value:
                    raise ValueError("invalid locator")
                data = json.dumps([scope, value], ensure_ascii=True).encode("ascii")
                result[key] = "loc-" + hmac.new(salt.encode("utf-8"), data, hashlib.sha256).hexdigest()
            elif key in CONTAINERS:
                result[key] = visit(value)
            elif key in ALREADY_SAFE_PROJECTED_PRESENTATION:
                if not isinstance(value, str) or unsafe(value):
                    raise ValueError("unsafe presentation")
                result[key] = value
            elif key in SENSITIVE_CONTENT:
                result[key] = REDACTED
            else:
                raise ValueError("unclassified field")
            if key in SENSITIVE_CONTENT | BOUNDED_LOCATOR_METADATA and unsafe(result[key]):
                raise ValueError("protected projection")
        return result

    return visit(record)


def configure(parser):
    parser.add_argument("input", type=Path)
    parser.add_argument("--registry", type=Path, action="append", required=True)
    parser.add_argument("--salt-file", type=Path, required=True)
    parser.add_argument("--scope", required=True)
    parser.set_defaults(run=run)


def run(args):
    def load(path):
        return json.loads(path.read_text(encoding="utf-8"))
    try:
        output = project(load(args.input), [load(p) for p in args.registry],
                         salt=args.salt_file.read_text(encoding="utf-8").strip(), scope=args.scope)
    except (OSError, ValueError):
        raise ValueError("privacy check rejected input") from None
    print(json.dumps(output, sort_keys=True))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    configure(parser)
    try:
        raise SystemExit(run(parser.parse_args()))
    except ValueError as error:
        parser.error(str(error))
