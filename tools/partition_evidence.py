#!/usr/bin/env python3
"""Partition a JSON array or JSONL stream into byte-bounded JSON arrays.

Record order and original JSON tokens are preserved. The destination must be new.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

SCHEMA = "wayslate-evidence-partition/v1"
DEFAULT_MAX_BYTES = 1024 * 1024
MANIFEST = "manifest.json"
_JSON_SPACE = " \t\r\n"


def _reject_constant(token):
    raise ValueError(f"invalid JSON constant: {token}")


# Keep number parsing exact and independent of interpreter integer-length limits.
_DECODER = json.JSONDecoder(parse_int=str, parse_float=str, parse_constant=_reject_constant)


def records(path: Path, input_format="json"):
    with path.open(encoding="utf-8", newline="") as stream:
        if input_format == "jsonl":
            for line in stream:
                raw = line.strip(_JSON_SPACE)
                if raw:
                    _DECODER.decode(raw)
                    yield raw.encode("utf-8")
            return
        if input_format != "json":
            raise ValueError(f"unsupported input format: {input_format}")

        # Fill in blocks, retaining only unread data and the current record.
        block_size = 64 * 1024
        buffer = stream.read(block_size)
        position = 0

        def next_token():
            nonlocal buffer, position
            while True:
                if position < len(buffer) and buffer[position] not in _JSON_SPACE:
                    return buffer[position]
                if position == len(buffer):
                    buffer = stream.read(block_size)
                    position = 0
                    if not buffer:
                        return ""
                else:
                    position += 1

        if next_token() != "[":
            raise ValueError("input must be a JSON array")
        position += 1
        token = next_token()
        if token != "]":
            while True:
                buffer = buffer[position:]
                position = 0
                while True:
                    try:
                        _, end = _DECODER.raw_decode(buffer)
                    except json.JSONDecodeError:
                        end = None
                    if end is not None:
                        tail = buffer[end:].lstrip(_JSON_SPACE)
                        if tail and tail[0] in ",]":
                            break
                    more = stream.read(block_size)
                    if not more:
                        raise ValueError("invalid or incomplete JSON array record")
                    buffer += more
                yield buffer[:end].encode("utf-8")
                position = end
                if next_token() == "]":
                    break
                position += 1
                if next_token() in ("", "]"):
                    raise ValueError("invalid trailing comma in JSON array")
        position += 1
        if next_token():
            raise ValueError("unexpected content after JSON array")


def _add_digest(digest, record):
    digest.update(len(record).to_bytes(8, "big"))
    digest.update(record)


def _chunk_name(index):
    return f"chunk-{index:06d}.json"


def _valid_limit(value, minimum):
    return type(value) is int and value >= minimum


def partition_evidence(source: Path, destination: Path, *, max_bytes=DEFAULT_MAX_BYTES,
                       max_records=None, input_format="json"):
    if not _valid_limit(max_bytes, 3) or (max_records is not None and not _valid_limit(max_records, 1)):
        raise ValueError("max_bytes must be at least 3 and max_records must be positive")
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(destination)
    manifest = {"schema": SCHEMA, "record_count": 0, "max_bytes": max_bytes,
                "max_records": max_records, "chunks": []}
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        staging = Path(temp) / "partition"
        staging.mkdir()
        chunk = []

        def flush():
            payload = b"[" + b",\n".join(chunk) + b"]\n"
            filename = _chunk_name(len(manifest["chunks"]) + 1)
            (staging / filename).write_bytes(payload)
            manifest["chunks"].append({
                "file": filename, "byte_count": len(payload), "record_count": len(chunk),
                "sha256": hashlib.sha256(payload).hexdigest(),
            })
            chunk.clear()

        size = 3
        for number, record in enumerate(records(source, input_format), 1):
            if len(record) + 3 > max_bytes:
                raise ValueError(f"record {number} exceeds the chunk byte limit")
            if chunk and (size + len(record) + 2 > max_bytes or len(chunk) == max_records):
                flush()
                size = 3
            size += len(record) + (2 if chunk else 0)
            chunk.append(record)
            _add_digest(digest, record)
            manifest["record_count"] = number
        if chunk:
            flush()
        manifest["records_sha256"] = digest.hexdigest()
        (staging / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        verify_partition(staging)
        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)
        staging.rename(destination)
    return manifest


def verify_partition(directory: Path, *, source: Path | None = None, input_format="json"):
    manifest = json.loads((directory / MANIFEST).read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("schema") != SCHEMA:
        raise ValueError("invalid evidence manifest schema")
    max_bytes = manifest.get("max_bytes")
    max_records = manifest.get("max_records")
    entries = manifest.get("chunks")
    if (not isinstance(entries, list) or not _valid_limit(max_bytes, 3)
            or (max_records is not None and not _valid_limit(max_records, 1))
            or not _valid_limit(manifest.get("record_count"), 0)):
        raise ValueError("invalid evidence manifest limits or counts")
    digest = hashlib.sha256()
    count = 0
    for index, entry in enumerate(entries, 1):
        filename = _chunk_name(index)
        if not isinstance(entry, dict) or entry.get("file") != filename:
            raise ValueError(f"invalid manifest entry for chunk {index}")
        chunk = directory / filename
        size = entry.get("byte_count")
        if (chunk.is_symlink() or not chunk.is_file() or not _valid_limit(size, 3)
                or size > max_bytes or chunk.stat().st_size != size):
            raise ValueError(f"chunk size mismatch: {filename}")
        if hashlib.sha256(chunk.read_bytes()).hexdigest() != entry.get("sha256"):
            raise ValueError(f"chunk digest mismatch: {filename}")
        chunk_count = 0
        for record in records(chunk):
            _add_digest(digest, record)
            chunk_count += 1
        if (not _valid_limit(entry.get("record_count"), 1) or chunk_count != entry["record_count"]
                or (max_records is not None and chunk_count > max_records)):
            raise ValueError(f"chunk record count mismatch: {filename}")
        count += chunk_count
    if {candidate.name for candidate in directory.glob("chunk-*.json")} != {
        _chunk_name(index) for index in range(1, len(entries) + 1)
    }:
        raise ValueError("unexpected chunk files")
    if count != manifest["record_count"] or digest.hexdigest() != manifest.get("records_sha256"):
        raise ValueError("partition record count or digest mismatch")
    if source is not None:
        expected = hashlib.sha256()
        for record in records(source, input_format):
            _add_digest(expected, record)
        if expected.digest() != digest.digest():
            raise ValueError("partition records differ from the source")
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    split = subparsers.add_parser("split")
    split.add_argument("source", type=Path)
    split.add_argument("directory", type=Path)
    split.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    split.add_argument("--max-records", type=int)
    verify = subparsers.add_parser("verify")
    verify.add_argument("directory", type=Path)
    verify.add_argument("--source", type=Path)
    for command in (split, verify):
        command.add_argument("--format", choices=("json", "jsonl"), default="json")
    args = parser.parse_args(argv)
    try:
        if args.command == "split":
            manifest = partition_evidence(args.source, args.directory, max_bytes=args.max_bytes,
                                          max_records=args.max_records, input_format=args.format)
        else:
            manifest = verify_partition(args.directory, source=args.source, input_format=args.format)
    except (OSError, ValueError) as exc:
        print(f"partition evidence: {exc}", file=sys.stderr)
        return 1
    print(f"OK: {manifest['record_count']} records in {len(manifest['chunks'])} chunks")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
