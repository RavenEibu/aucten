"""Resolve only explicit, unambiguous references into directed chunk edges."""
import posixpath
import re
from collections import defaultdict
from pathlib import PurePosixPath
from urllib.parse import unquote

REFERENCE = re.compile(
    r"\[[^\]\n]*\]\((?P<link>[^)\n]+)\)"
    r"|(?<![\w-])(?P<named>(?:skill|lesson):[\w-]+)"
    r"|(?<![\w/.-])(?P<qualified>[\w-]+:(?!//)[\w./%-]+(?::L\d+(?:-L\d+)?(?:@[\w-]+)?)?)"
    r"|(?<![\w/.-])(?P<file>(?:[\w-]+:)?(?:[\w./-]+/)?[\w.-]+\.[\w-]+"
    r"(?::L\d+(?:-L\d+)?(?:@[\w-]+)?)?)(?![\w/-])"
    r"|(?<![\w/])(?P<alias>/[\w-]+|[A-Z]{2,}-\d+|\d{8}T\d{6}Z-[\w-]+)(?![\w/-])"
)


def rebuild_edges(db):
    db.execute("""CREATE TABLE IF NOT EXISTS edges(src INTEGER, dst INTEGER,
               kind TEXT DEFAULT 'EXPLICIT', PRIMARY KEY(src,dst))""")
    db.execute("DELETE FROM edges")
    paths = defaultdict(list)
    aliases = defaultdict(set)
    for row in db.execute("SELECT repo,path,start,end,id,revision FROM chunks ORDER BY start"):
        repo, path, start, end, cid, revision = row
        paths[repo, path].append((start, end, cid, revision))
        file = PurePosixPath(path)
        if file.name == "SKILL.md":
            aliases[repo, "/" + file.parent.name].add((repo, path))
        if "lessons" in file.parts or "applied" in file.parts:
            aliases[repo, file.stem].add((repo, path))

    for repo, path, text, src in db.execute("SELECT repo,path,text,id FROM chunks"):
        for match in REFERENCE.finditer(text):
            line = end_line = revision = None
            if match["alias"] or match["named"]:
                alias = match["alias"]
                if match["named"]:
                    kind, name = match["named"].split(":", 1)
                    alias = "/" + name if kind == "skill" else name
                targets = aliases[repo, alias]
                if len(targets) != 1:
                    continue
                key = next(iter(targets))
            else:
                ref = unquote(match["link"] or match["qualified"] or match["file"]).split("#")[0]
                if not match["link"]:
                    ref = ref.rstrip(".")
                if "://" in ref or not ref:
                    continue
                location = re.search(r":L(\d+)(?:-L(\d+))?(?:@([\w-]+))?$", ref)
                if location:
                    line = int(location[1])
                    end_line = int(location[2] or line)
                    revision = location[3]
                    ref = ref[:location.start()]
                if ":" in ref:
                    target_repo, target = ref.split(":", 1)
                    key = target_repo, target
                else:
                    relative = posixpath.normpath(posixpath.join(posixpath.dirname(path), ref))
                    key = repo, relative
                    if key not in paths and not match["link"]:
                        key = repo, ref
            for start, end, dst, target_revision in paths.get(key, ()):
                if (line is None or start <= line <= end_line <= end) and revision in (None, target_revision):
                    if src != dst:
                        db.execute("INSERT OR IGNORE INTO edges(src,dst) VALUES(?,?)", (src, dst))
                    break
