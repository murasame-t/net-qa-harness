"""Analyze synthetic or generic Linux/router serial logs for stability anomalies."""

import re
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_PATTERNS: dict[str, re.Pattern[str]] = {
    "kernel_panic": re.compile(r"Kernel panic\b|Call Trace:", re.IGNORECASE),
    "oom_killer": re.compile(r"Out of memory:|Killed process \d+", re.IGNORECASE),
    "watchdog_reset": re.compile(r"watchdog.*reset|soft lockup", re.IGNORECASE),
    "wifi_disconnect": re.compile(
        r"AP-STA-DISCONNECTED|deauthenticated|roaming failed",
        re.IGNORECASE,
    ),
    "boot_banner": re.compile(r"Linux version \d+\.\d+", re.IGNORECASE),
}


@dataclass(frozen=True)
class LogFinding:
    """Single anomaly match inside a console log."""

    category: str
    line_number: int
    excerpt: str


@dataclass(frozen=True)
class LogAnalysisReport:
    """Aggregated summary returned by :func:`analyze_log_text`."""

    total_lines: int
    counts: dict[str, int]
    findings: list[LogFinding] = field(default_factory=list)

    @property
    def is_healthy(self) -> bool:
        """Return True when no critical stability events were detected."""
        critical = ("kernel_panic", "oom_killer", "watchdog_reset")
        return all(self.counts.get(key, 0) == 0 for key in critical) and (
            self.counts.get("boot_banner", 0) <= 1
        )

    def to_dict(self) -> dict[str, object]:
        """Serialize report into a JSON-friendly dictionary."""
        return {
            "total_lines": self.total_lines,
            "is_healthy": self.is_healthy,
            "counts": dict(self.counts),
            "finding_count": len(self.findings),
            "sample_findings": [
                {
                    "category": item.category,
                    "line_number": item.line_number,
                    "excerpt": item.excerpt,
                }
                for item in self.findings[:10]
            ],
        }


def analyze_log_text(
    text: str,
    *,
    patterns: dict[str, re.Pattern[str]] | None = None,
    max_line_chars: int = 200,
) -> LogAnalysisReport:
    """Scan log text for stability events and return structured counts and excerpts."""
    active_patterns = patterns or DEFAULT_PATTERNS
    counts = {key: 0 for key in active_patterns}
    findings: list[LogFinding] = []
    lines = text.splitlines()

    for idx, raw_line in enumerate(lines, start=1):
        cleaned = raw_line.replace("\x00", "").strip()
        if not cleaned:
            continue
        for category, pattern in active_patterns.items():
            if pattern.search(cleaned):
                counts[category] += 1
                findings.append(
                    LogFinding(
                        category=category,
                        line_number=idx,
                        excerpt=cleaned[:max_line_chars],
                    )
                )

    return LogAnalysisReport(total_lines=len(lines), counts=counts, findings=findings)


def analyze_log_file(path: Path, *, encoding: str = "utf-8") -> LogAnalysisReport:
    """Read a log file safely (replacing invalid serial bytes) and analyze it."""
    text = path.read_text(encoding=encoding, errors="replace")
    return analyze_log_text(text)
