"""Shared screening policy for lessons and knowledge chunks."""
import re

SECRET = re.compile(
    r"""\b(?:password|passwd|pwd|(?:access[_-]?)?token|secret|api[_-]?key|access[_-]?key)"""
    r"""["']?[ \t]*[:=][ \t]*(?:"[^"\r\n]{4,}"|'[^'\r\n]{4,}'|`[^`\r\n]{4,}`|[^\s"'`]{4,})"""
    r"|BEGIN (?:[A-Z0-9-]+ )*PRIVATE KEY"
    r"|\b(?:glpat|glrt|gldt|ghp|gho|ghs|ghu|github_pat|xox[abp])[-_][A-Za-z0-9_.-]{12,}"
    r"|\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,}"
    r"|\bsk-[A-Za-z0-9_-]{16,}"
    r"|\bAKIA[0-9A-Z]{16}"
    r"|\bAIza[0-9A-Za-z_-]{35}\b"
    r"|\bya29\.[0-9A-Za-z._-]{10,}"
    r"|\bhf_[0-9A-Za-z]{20,}"
    r"|\bBearer[ \t]+[A-Za-z0-9._~+/=-]{16,}"
    r"|\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|rediss|amqp|amqps)://[^:\s/]+:[^@\s]{4,}@"
    r"|\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*",
    re.IGNORECASE,
)


def has_secret(text: str) -> bool:
    return bool(SECRET.search(text))
