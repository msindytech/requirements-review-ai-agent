"""Rule-based requirements quality checker.

Flags common problems that make a requirement ambiguous or hard to verify,
based on widely used requirements-writing guidance (for example, INCOSE's
characteristics of good requirements: unambiguous, verifiable, singular).

This module has no third-party dependencies, so it can run on its own:
    python req_checker.py sample_requirements.txt
"""

import re
import sys

# Words that make a requirement subjective or impossible to test.
VAGUE_TERMS = [
    "quickly", "fast", "slow", "user-friendly", "user friendly", "easy", "simple",
    "intuitive", "adequate", "sufficient", "appropriate", "as needed",
    "as required", "as appropriate", "if possible", "where possible", "etc",
    "and so on", "approximately", "about", "minimize", "maximize", "robust",
    "flexible", "efficient", "reliable", "seamless", "state-of-the-art",
    "best", "optimal", "normal", "reasonable", "some", "several", "many",
    "high", "low", "large", "small", "timely", "periodically",
]

# Weak verbs that do not create a binding requirement.
WEAK_VERBS = ["should", "may", "might", "could", "can", "will", "would"]

# Placeholders that mean the requirement is not finished.
PLACEHOLDERS = ["tbd", "tbr", "tbc", "tbs"]

# Performance words that usually need a number and a unit to be testable.
PERFORMANCE_WORDS = [
    "respond", "response", "speed", "latency", "accuracy", "operate for",
    "battery life", "capacity", "throughput", "duration", "within",
]

ID_PATTERN = re.compile(r"^\s*([A-Za-z]+[-_]?\d+)\s*[:.)-]\s*(.+)$")


def parse_requirements(text: str) -> list[dict]:
    """Split raw text into requirements. Lines starting with # are comments."""
    requirements = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = ID_PATTERN.match(line)
        if match:
            req_id, body = match.group(1), match.group(2).strip()
        else:
            req_id, body = f"REQ-{len(requirements) + 1:03d}", line
        requirements.append({"id": req_id, "text": body})
    return requirements


def _has_word(text: str, word: str) -> bool:
    return re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", text) is not None


def check_requirement(req_text: str) -> list[str]:
    """Return a list of issues found in one requirement."""
    issues = []
    lower = req_text.lower()
    shall_count = len(re.findall(r"\bshall\b", lower))

    if shall_count == 0:
        weak = [v for v in WEAK_VERBS if _has_word(lower, v)]
        if weak:
            issues.append(f"Weak verb '{weak[0]}' used instead of 'shall' (not binding)")
        else:
            issues.append("Missing 'shall' (not written as a binding requirement)")

    if shall_count > 1:
        issues.append("More than one 'shall' (not singular; split into separate requirements)")
    elif re.search(r"\band\b.*\band\b", lower) or "and/or" in lower:
        issues.append("Possible compound requirement ('and' joins several actions; check it is singular)")

    vague = [t for t in VAGUE_TERMS if _has_word(lower, t)]
    if vague:
        issues.append("Vague term(s): " + ", ".join(f"'{t}'" for t in vague))

    placeholders = [p.upper() for p in PLACEHOLDERS if _has_word(lower, p)]
    if placeholders:
        issues.append("Unresolved placeholder: " + ", ".join(placeholders))

    if any(_has_word(lower, w) for w in PERFORMANCE_WORDS) and not re.search(r"\d", lower):
        issues.append("Performance requirement with no number or unit (not measurable)")

    if re.search(r"\bshall not\b", lower):
        issues.append("Negative requirement ('shall not') is hard to verify; state the required behavior if possible")

    return issues


def analyze_requirements(text: str) -> list[dict]:
    """Check every requirement in the text and return the findings."""
    results = []
    for req in parse_requirements(text):
        results.append({**req, "issues": check_requirement(req["text"])})
    return results


def format_report(results: list[dict]) -> str:
    """Turn findings into a readable plain-text report."""
    flagged = [r for r in results if r["issues"]]
    lines = [
        f"Requirements checked: {len(results)}",
        f"Requirements with issues: {len(flagged)}",
        "",
    ]
    for r in results:
        status = "ISSUES" if r["issues"] else "OK"
        lines.append(f"[{status}] {r['id']}: {r['text']}")
        for issue in r["issues"]:
            lines.append(f"    - {issue}")
    return "\n".join(lines)


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "sample_requirements.txt"
    with open(path, encoding="utf-8") as f:
        print(format_report(analyze_requirements(f.read())))
