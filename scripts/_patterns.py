"""Shared secret patterns. Detection is best-effort: a hit means 'look before saving', not proof."""
import re

SECRET_PATTERNS = [
    ("private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("API key (sk-...)", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("password/secret assignment", re.compile(
        r"(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*['\"]?(?!\s|\*|<|\$|\{|your|example|changeme|xxx)[^\s'\"]{8,}")),
]

# File names that must never be summarized into a vault.
SENSITIVE_NAMES = re.compile(
    r"(?i)(^\.env(\..*)?$|^id_(rsa|dsa|ecdsa|ed25519)(\.pub)?$|\.pem$|\.key$|\.p12$|\.pfx$|\.keystore$|"
    r"^credentials(\..*)?$|^secrets?(\..*)?$|^\.npmrc$|^\.pypirc$|^\.netrc$|\.kdbx$)")


def find_secrets(text):
    """Return a list of (label, line_number) for suspected secrets in text."""
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        for label, rx in SECRET_PATTERNS:
            if rx.search(line):
                hits.append((label, n))
                break
    return hits
