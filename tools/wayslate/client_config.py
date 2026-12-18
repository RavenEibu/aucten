"""Edit just the Wayslate server entry and validate the resulting configuration."""
import json
import re
import tomllib


def _servers(data, key):
    if not isinstance(data, dict) or not isinstance(data.get(key, {}), dict):
        raise ValueError(f"expected a configuration object with an optional {key} object")
    return data.get(key, {})


def edit_toml(raw, command, uninstall):
    data = tomllib.loads(raw)
    servers = _servers(data, "mcp_servers")
    if uninstall and "wayslate" not in servers:
        return raw
    newline = "\r\n" if "\r\n" in raw else "\n"
    kept = []
    in_server = False
    in_parent = False
    inserted = False
    settings = newline.join(("command = " + json.dumps(command, ensure_ascii=False), 'args = ["mcp"]', ""))
    for line in raw.splitlines(keepends=True):
        if line.lstrip().startswith("["):
            try:
                header = tomllib.loads(line)
            except tomllib.TOMLDecodeError:
                pass
            else:
                table = header.get("mcp_servers", {})
                in_server = isinstance(table, dict) and "wayslate" in table
                in_parent = in_server and table["wayslate"] == {}
                if in_parent and not uninstall:
                    kept.append(line.rstrip("\r\n") + newline + settings)
                    inserted = True
                    continue
        if in_server and uninstall:
            continue
        if in_parent and re.match(r'^\s*(?:command|args)\s*=', line):
            continue
        kept.append(line)
    updated = "".join(kept)
    if uninstall:
        servers.pop("wayslate")
        if not servers:
            data.pop("mcp_servers")
    else:
        server = servers.setdefault("wayslate", {})
        if not isinstance(server, dict):
            raise ValueError("expected a Wayslate server table")
        server.update(command=command, args=["mcp"])
        data["mcp_servers"] = servers
        if not inserted:
            if updated and not updated.endswith("\n"):
                updated += newline
            updated += "[mcp_servers.wayslate]" + newline + settings
    parsed = tomllib.loads(updated)
    if uninstall and parsed.get("mcp_servers") == {}:
        parsed.pop("mcp_servers")
    if parsed != data:
        raise ValueError("cannot safely edit this TOML layout")
    return updated


# Mask comments and trailing commas without shifting the offsets of any values.
_TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|//[^\r\n]*|/\*.*?\*/', re.S)


def _mask(raw):
    text = _TOKEN.sub(lambda m: m[0] if m[0].startswith('"') else " " * len(m[0]), raw)
    return re.sub(r'"(?:\\.|[^"\\])*"|,(?=\s*[}\]])', lambda m: " " if m[0] == "," else m[0], text)


def _members(text, start):
    decoder = json.JSONDecoder()
    pos = start + 1
    while True:
        pos = re.compile(r"\s*").match(text, pos).end()
        if text[pos] == "}":
            return
        key, end = decoder.raw_decode(text, pos)
        value = re.compile(r"\s*:\s*").match(text, end).end()
        _, end = decoder.raw_decode(text, value)
        yield key, pos, value, end
        comma = re.compile(r"\s*,").match(text, end)
        if not comma:
            return
        pos = comma.end()


def edit_json(raw, section, entry, *, jsonc):
    raw = raw if raw.strip() else "{}"
    text = _mask(raw) if jsonc else raw
    data = json.loads(text)
    servers = _servers(data, section)
    if entry is None and "wayslate" not in servers:
        return raw
    start = len(text) - len(text.lstrip())
    key = section
    if section in data:
        start = next(v for k, _, v, _ in _members(text, start) if k == section)
        key = "wayslate"
    members = list(_members(text, start))
    if entry is None:
        del servers["wayslate"]
        index = next(i for i, member in enumerate(members) if member[0] == key)
        _, left, _, right = members[index]
        if index + 1 < len(members):
            right = text.index(",", right) + 1
        elif index:
            left = text.index(",", members[index - 1][3])
        else:
            # A trailing comma is masked in text. Remove it if present.
            right = text.index("}", right)
        updated = raw[:left] + raw[right:]
    else:
        if isinstance(servers.get("wayslate"), dict):
            entry = {**servers["wayslate"], **entry}
        servers["wayslate"] = entry
        data[section] = servers
        encoded = json.dumps(entry if key == "wayslate" else servers, ensure_ascii=False)
        for name, _, left, right in members:
            if name == key:
                updated = raw[:left] + encoded + raw[right:]
                break
        else:
            insert = json.dumps(key) + ": " + encoded + ("," if members else "")
            updated = raw[:start + 1] + insert + raw[start + 1:]
    if json.loads(_mask(updated) if jsonc else updated) != data:
        raise ValueError("cannot safely edit this JSON layout")
    return updated
