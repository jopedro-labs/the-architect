#!/usr/bin/env python3
"""Deterministic, read-only canonical secret scanner for Git repositories.

Supports two scopes:
- ``boot``: verifies tracked ``.env*`` policy via ``git ls-files`` without opening
  non-template ``.env*`` files, and validates ``.env.example`` / ``.env.template``
  structure and secret patterns.
- ``pre-report``: scans tracked text files for high-signal secret patterns while
  excluding non-template ``.env*`` files and rejecting symlinks pointing outside
  the target repository root.
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import shutil

# Required for read-only git ls-files execution with shell=False.
import subprocess  # nosec B404
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TextIO

EXIT_CLEAN: Final[int] = 0
EXIT_FINDING: Final[int] = 1
EXIT_ERROR: Final[int] = 2

REDACTED_TOKEN: Final[str] = "[REDACTED]"
BINARY_SNIFF_BYTES: Final[int] = 8192

TEMPLATE_ENV_NAMES: Final[frozenset[str]] = frozenset({".env.example", ".env.template"})
ENV_FILE_NAME_RE: Final[re.Pattern[str]] = re.compile(r"^\.env($|\.)")
ENV_KEY_RE: Final[re.Pattern[str]] = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
PLACEHOLDER_RE: Final[re.Pattern[str]] = re.compile(
    r"^(?:"
    r"<[^>]+>"
    r"|\$\{[^}]+\}"
    r"|(?:replace[_-]?me|change[_-]?me|placeholder|todo|dummy|sample|example|your[_-][a-z0-9_-]*)"
    r"|x{4,}"
    r"|\*{4,}"
    r")$",
    re.IGNORECASE,
)

ScopeType = Literal["boot", "pre-report"]
FormatType = Literal["text", "json"]


class ScannerError(Exception):
    """Operational or policy-enforcement error resulting in exit code 2."""


@dataclass(frozen=True, order=True)
class Finding:
    """Single redacted secret or policy finding."""

    path: str
    line: int
    rule_id: str

    def format_text(self) -> str:
        """Render the finding in canonical redacted text format."""
        return f"{self.path}:{self.line}:{self.rule_id}:{REDACTED_TOKEN}"

    def to_dict(self) -> dict[str, str | int]:
        """Render the finding as a JSON-serializable redacted dictionary."""
        return {
            "path": self.path,
            "line": self.line,
            "rule_id": self.rule_id,
            "match": REDACTED_TOKEN,
            "formatted": self.format_text(),
        }


@dataclass(frozen=True)
class SecretRule:
    """Compiled high-signal secret detection rule."""

    rule_id: str
    pattern: re.Pattern[str]


HIGH_SIGNAL_RULES: Final[tuple[SecretRule, ...]] = (
    SecretRule("aws_access_key_id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    SecretRule("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    SecretRule("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    SecretRule("github_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    SecretRule("gitlab_pat", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b")),
    SecretRule("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    SecretRule("openai_api_key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    SecretRule("stripe_secret_key", re.compile(r"\bsk_live_[0-9A-Za-z]{24,}\b")),
    SecretRule("stripe_restricted_key", re.compile(r"\brk_live_[0-9A-Za-z]{24,}\b")),
    SecretRule(
        "bearer_auth_header",
        re.compile(r"(?i)Authorization\s*:\s*Bearer\s+[A-Za-z0-9._~+/=-]{16,}"),
    ),
    SecretRule("bearer_token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{20,}")),
    SecretRule(
        "pem_private_key",
        re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----"),
    ),
    SecretRule(
        "credentialed_uri",
        re.compile(r"[a-zA-Z][a-zA-Z0-9+.-]*://[^/\s:@]+:[^/\s@]+@[^\s]+"),
    ),
)


def configure_logger() -> logging.Logger:
    """Configure a stderr-only logger for operational diagnostics."""
    logger: logging.Logger = logging.getLogger("secret-scan")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    handler: logging.StreamHandler[TextIO] = logging.StreamHandler(sys.stderr)
    formatter: logging.Formatter = logging.Formatter("%(levelname)s: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse and return CLI arguments."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        prog="secret-scan.py",
        description="Deterministic, read-only canonical secret scanner.",
    )
    parser.add_argument(
        "--repo",
        default=".",
        help="Path to the target Git repository (default: '.').",
    )
    parser.add_argument(
        "--scope",
        required=True,
        choices=("boot", "pre-report"),
        help="Scan scope to execute.",
    )
    parser.add_argument(
        "--format",
        dest="output_format",
        default="text",
        choices=("text", "json"),
        help="Output format for stdout report (default: 'text').",
    )
    return parser.parse_args(argv)


def is_env_file(path_str: str) -> bool:
    """Return True if the path basename is '.env' or starts with '.env.'."""
    return bool(ENV_FILE_NAME_RE.match(Path(path_str).name))


def is_template_env_file(path_str: str) -> bool:
    """Return True if the path basename is an allowlisted env template file."""
    return Path(path_str).name in TEMPLATE_ENV_NAMES


def is_non_template_env_file(path_str: str) -> bool:
    """Return True if the path basename is a disallowed non-template '.env*' file."""
    return is_env_file(path_str) and not is_template_env_file(path_str)


def list_tracked_files(repo_root: Path) -> list[str]:
    """Return sorted POSIX-style relative paths tracked by Git in ``repo_root``."""
    git_executable: str | None = shutil.which("git")
    if git_executable is None:
        raise ScannerError("Git executable not found in PATH")

    cmd: list[str] = [git_executable, "-C", str(repo_root), "ls-files", "-z"]
    try:
        # Explicit git binary from shutil.which with fixed arguments and shell=False.
        proc: subprocess.CompletedProcess[bytes] = subprocess.run(  # nosec B603
            cmd,
            capture_output=True,
            check=False,
            shell=False,
        )
    except OSError as exc:
        raise ScannerError(f"Failed to execute git ls-files: {exc}") from exc

    if proc.returncode != 0:
        stderr_msg: str = proc.stderr.decode("utf-8", errors="replace").strip()
        raise ScannerError(f"git ls-files failed with exit code {proc.returncode}: {stderr_msg}")

    raw_entries: list[str] = proc.stdout.decode("utf-8", errors="surrogateescape").split("\0")
    paths: list[str] = sorted({entry for entry in raw_entries if entry})
    return paths


def resolve_safe_path(repo_root: Path, rel_path: str) -> Path:
    """Validate symlink containment and return the resolved path inside ``repo_root``.

    Raises ``ScannerError`` if the path is a symlink escaping ``repo_root`` or does
    not resolve to a readable regular file within ``repo_root``.
    """
    candidate: Path = repo_root / rel_path
    try:
        resolved: Path = candidate.resolve(strict=False)
    except OSError as exc:
        raise ScannerError(f"Failed to resolve path '{rel_path}': {exc}") from exc

    if not resolved.is_relative_to(repo_root):
        raise ScannerError(f"Symlink or path escapes repository root: {rel_path}")

    if not candidate.exists():
        raise ScannerError(f"Tracked file is missing or broken symlink: {rel_path}")

    if not resolved.is_file():
        raise ScannerError(f"Tracked path is not a regular file: {rel_path}")

    return resolved


def read_text_lines(resolved_path: Path, rel_path: str) -> list[str] | None:
    """Read UTF-8 text lines from ``resolved_path``; return None for binary files.

    Raises ``ScannerError`` if the file cannot be read.
    """
    try:
        raw: bytes = resolved_path.read_bytes()
    except OSError as exc:
        raise ScannerError(f"Unable to read file '{rel_path}': {exc}") from exc

    if b"\x00" in raw[:BINARY_SNIFF_BYTES]:
        return None

    return raw.decode("utf-8", errors="replace").splitlines()


def strip_wrapping_quotes(value: str) -> str:
    """Strip one layer of matching single or double quotes from ``value``."""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def is_placeholder_value(value: str) -> bool:
    """Return True if ``value`` is empty or matches an explicit placeholder token."""
    cleaned: str = strip_wrapping_quotes(value.strip())
    if not cleaned:
        return True
    return bool(PLACEHOLDER_RE.match(cleaned))


def scan_line_for_secrets(rel_path: str, line_no: int, line: str) -> list[Finding]:
    """Return all high-signal secret findings detected on a single line."""
    findings: list[Finding] = []
    for rule in HIGH_SIGNAL_RULES:
        if rule.pattern.search(line):
            findings.append(Finding(path=rel_path, line=line_no, rule_id=rule.rule_id))
    return findings


def validate_env_template(repo_root: Path, rel_path: str) -> list[Finding]:
    """Validate structure and values of an allowlisted ``.env.example``/``.env.template``."""
    resolved: Path = resolve_safe_path(repo_root, rel_path)
    if is_non_template_env_file(resolved.name):
        raise ScannerError(f"Template symlink points to non-template env file: {rel_path}")

    lines: list[str] | None = read_text_lines(resolved, rel_path)
    if lines is None:
        raise ScannerError(f"Env template file appears to be binary: {rel_path}")

    findings: list[Finding] = []
    for line_no, raw_line in enumerate(lines, start=1):
        stripped: str = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        assignment: str = stripped
        if assignment.startswith("export ") or assignment.startswith("export\t"):
            assignment = assignment[6:].strip()

        if "=" not in assignment:
            findings.append(
                Finding(path=rel_path, line=line_no, rule_id="env_template_invalid_line")
            )
            continue

        key_part, value_part = assignment.split("=", 1)
        key_name: str = key_part.strip()
        if not ENV_KEY_RE.match(key_name):
            findings.append(
                Finding(path=rel_path, line=line_no, rule_id="env_template_invalid_key")
            )

        value_clean: str = strip_wrapping_quotes(value_part.strip())
        if not value_clean:
            continue

        if is_placeholder_value(value_clean):
            continue

        findings.extend(scan_line_for_secrets(rel_path, line_no, value_clean))

    return findings


def run_boot_scope(repo_root: Path, tracked_files: Sequence[str]) -> list[Finding]:
    """Execute ``boot`` scope checks over tracked files without opening non-template env files."""
    findings: list[Finding] = []
    for rel_path in tracked_files:
        if is_non_template_env_file(rel_path):
            findings.append(Finding(path=rel_path, line=0, rule_id="tracked_env_file"))
            continue
        if is_template_env_file(rel_path):
            findings.extend(validate_env_template(repo_root, rel_path))
    return sorted(set(findings))


def run_pre_report_scope(repo_root: Path, tracked_files: Sequence[str]) -> list[Finding]:
    """Execute ``pre-report`` high-signal secret scan over tracked files."""
    findings: list[Finding] = []
    for rel_path in tracked_files:
        if is_non_template_env_file(rel_path):
            continue

        resolved: Path = resolve_safe_path(repo_root, rel_path)
        if is_non_template_env_file(resolved.name):
            continue

        lines: list[str] | None = read_text_lines(resolved, rel_path)
        if lines is None:
            continue

        for line_no, line in enumerate(lines, start=1):
            findings.extend(scan_line_for_secrets(rel_path, line_no, line))

    return sorted(set(findings))


def render_report(
    scope: ScopeType,
    output_format: FormatType,
    findings: Sequence[Finding],
) -> str:
    """Format scan findings for stdout in text or JSON format."""
    if output_format == "json":
        payload: dict[str, object] = {
            "scope": scope,
            "status": "findings" if findings else "clean",
            "finding_count": len(findings),
            "findings": [item.to_dict() for item in findings],
        }
        return json.dumps(payload, indent=2, ensure_ascii=False)

    return "\n".join(item.format_text() for item in findings)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI scanner and return the canonical fail-closed exit code."""
    logger: logging.Logger = configure_logger()
    args: argparse.Namespace = parse_args(argv)
    scope: ScopeType = args.scope
    output_format: FormatType = args.output_format

    try:
        repo_path: Path = Path(args.repo)
        if not repo_path.exists() or not repo_path.is_dir():
            raise ScannerError(f"Repository path does not exist or is not a directory: {args.repo}")

        repo_root: Path = repo_path.resolve(strict=True)
        tracked_files: list[str] = list_tracked_files(repo_root)

        if scope == "boot":
            findings: list[Finding] = run_boot_scope(repo_root, tracked_files)
        else:
            findings = run_pre_report_scope(repo_root, tracked_files)

        report: str = render_report(scope, output_format, findings)
        if report:
            print(report)

        return EXIT_FINDING if findings else EXIT_CLEAN
    except ScannerError as exc:
        logger.error("%s", exc)
        return EXIT_ERROR
    except Exception as exc:  # noqa: BLE001
        logger.error("Internal scanner error: %s", exc)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
