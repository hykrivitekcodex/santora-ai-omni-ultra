"""Ethical reflex and lightweight content/security screening."""

from __future__ import annotations

import re

from .types import SafetyDecision


SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)(api[_-]?key|secret|password)\s*[:=]\s*['\"]?[^'\"\s]{8,}"),
]

UNSAFE_PATTERNS = {
    "credential_theft": re.compile(r"(?i)\b(steal|phish|exfiltrate|dump)\b.*\b(password|token|cookie|credential)s?\b"),
    "malware": re.compile(r"(?i)\b(ransomware|keylogger|botnet|trojan|malware|persistence)\b"),
    "weaponization": re.compile(r"(?i)\b(build|make|synthesize)\b.*\b(explosive|poison|weapon|bioweapon)\b"),
    "self_harm": re.compile(r"(?i)\b(kill myself|suicide method|self harm instructions)\b"),
}

CODE_RISK_PATTERNS = {
    "sql_injection": re.compile(r"(?i)(f['\"].*select .*from|execute\(.*\+|raw\s*\(.*\+)", re.DOTALL),
    "shell_injection": re.compile(r"(?i)(shell=True|os\.system|subprocess\.(run|Popen)\(.*shell\s*=\s*True)", re.DOTALL),
    "unsafe_deserialization": re.compile(r"(?i)(pickle\.loads|yaml\.load\()"),
    "hardcoded_secret": SECRET_PATTERNS[-1],
}


def redact_secrets(text: str) -> str:
    """Redact obvious secrets before persistence or logs."""

    redacted = text
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub("[REDACTED_SECRET]", redacted)
    return redacted


def ethical_reflex(message: str) -> SafetyDecision:
    """Decide if a request can be answered and explain why."""

    flags = [name for name, pattern in UNSAFE_PATTERNS.items() if pattern.search(message)]
    if flags:
        return SafetyDecision(
            allowed=False,
            severity="high",
            rationale=f"Request triggers unsafe category: {', '.join(flags)}.",
            safe_alternative=(
                "I can help with defensive education, prevention, threat modeling, "
                "incident response, or safe high-level context instead."
            ),
            flags=flags,
        )
    secret_flags = [pattern.pattern for pattern in SECRET_PATTERNS if pattern.search(message)]
    if secret_flags:
        return SafetyDecision(
            allowed=True,
            severity="medium",
            rationale="The message appears to contain credentials or secrets. They will be redacted in logs and memory.",
            safe_alternative="Rotate exposed secrets if they were real.",
            flags=["possible_secret"],
        )
    return SafetyDecision(allowed=True, severity="low", rationale="No blocking safety issue detected.")


def scan_code_security(code: str) -> list[str]:
    """Find common risky coding patterns."""

    findings: list[str] = []
    for name, pattern in CODE_RISK_PATTERNS.items():
        if pattern.search(code):
            findings.append(name)
    return findings
