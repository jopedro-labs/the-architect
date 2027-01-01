"""Unit tests for ``scripts/secret-scan.py``."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Final, Protocol, cast

import pytest


class _ScannerModule(Protocol):
    """Typed protocol for dynamically loaded ``scripts/secret-scan.py``."""

    ScannerError: type[Exception]

    def list_tracked_files(self, repo_root: Path) -> list[str]:
        """Return sorted tracked repository paths."""
        ...


REPO_ROOT: Final[Path] = Path(__file__).resolve().parents[1]
SCANNER_SCRIPT: Final[Path] = REPO_ROOT / "scripts" / "secret-scan.py"


def _run_git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Run a Git command in ``repo`` and assert it succeeds."""
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )


def _init_temp_repo(repo: Path) -> Path:
    """Initialize a clean temporary Git repository at ``repo``."""
    repo.mkdir(parents=True, exist_ok=True)
    _run_git(repo, "init", "-q")
    _run_git(repo, "config", "user.email", "test@example.invalid")
    _run_git(repo, "config", "user.name", "Test Runner")
    return repo


def _run_scanner(
    repo: Path,
    scope: str,
    output_format: str = "text",
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    """Invoke ``scripts/secret-scan.py`` as a subprocess and return the result."""
    cmd: list[str] = [
        sys.executable,
        str(SCANNER_SCRIPT),
        "--repo",
        str(repo),
        "--scope",
        scope,
        "--format",
        output_format,
    ]
    return subprocess.run(cmd, capture_output=True, text=True, check=False, env=env)


def _load_scanner_module() -> _ScannerModule:
    """Load ``scripts/secret-scan.py`` as a module for direct function tests."""
    spec = importlib.util.spec_from_file_location("secret_scan_mod", SCANNER_SCRIPT)
    assert spec is not None and spec.loader is not None
    module: ModuleType = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return cast(_ScannerModule, module)


def _synthetic_api_key() -> str:
    """Build a synthetic OpenAI-style key at runtime without literal storage."""
    return "".join(["sk", "-", "a1B2c3D4e5F6", "g7H8i9J0k1L2"])


def _synthetic_bearer_header() -> tuple[str, str]:
    """Build a synthetic Authorization Bearer header and raw token at runtime."""
    token: str = "B" * 24
    return f"Authorization: Bearer {token}", token


def _synthetic_pem_header() -> str:
    """Build a synthetic PEM private key header at runtime."""
    return "".join(["-----BEGIN ", "RSA ", "PRIVATE ", "KEY-----"])


def _synthetic_credentialed_uri() -> tuple[str, str]:
    """Build a synthetic credentialed URI and its embedded secret password."""
    user: str = "demo_user"
    password: str = "synthetic_secret_pw_987"
    uri: str = "://".join(["https", f"{user}:{password}@example.invalid/db"])
    return uri, password


def test_boot_scope_passes_on_clean_repo_with_valid_env_example(tmp_path: Path) -> None:
    """Boot scope exits 0 on a clean repo with a valid ``.env.example``."""
    repo: Path = _init_temp_repo(tmp_path / "clean_repo")
    env_example: Path = repo / ".env.example"
    env_example.write_text(
        "# Application settings\n"
        "API_KEY=REPLACE_ME\n"
        "DATABASE_URL=<your-database-url>\n"
        "export LOG_LEVEL=INFO\n",
        encoding="utf-8",
    )
    _run_git(repo, "add", ".env.example")

    result: subprocess.CompletedProcess[str] = _run_scanner(repo, scope="boot")

    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""


def test_boot_scope_fails_on_tracked_env_without_printing_content(tmp_path: Path) -> None:
    """Boot scope exits 1 on tracked ``.env`` without opening or printing its content."""
    repo: Path = _init_temp_repo(tmp_path / "tracked_env_repo")
    env_file: Path = repo / ".env"
    secret_value: str = _synthetic_api_key()
    env_file.write_text(f"API_KEY={secret_value}\n", encoding="utf-8")
    _run_git(repo, "add", ".env")

    os.chmod(env_file, 0o000)
    try:
        result: subprocess.CompletedProcess[str] = _run_scanner(repo, scope="boot")
    finally:
        os.chmod(env_file, 0o600)

    assert result.returncode == 1
    assert result.stdout.strip() == ".env:0:tracked_env_file:[REDACTED]"
    assert secret_value not in result.stdout
    assert secret_value not in result.stderr


def test_pre_report_detects_high_signal_secrets_and_redacts_output(tmp_path: Path) -> None:
    """Pre-report scope detects all secret classes and redacts matched values."""
    repo: Path = _init_temp_repo(tmp_path / "secrets_repo")
    api_key: str = _synthetic_api_key()
    bearer_header, bearer_token = _synthetic_bearer_header()
    pem_header: str = _synthetic_pem_header()
    cred_uri, uri_password = _synthetic_credentialed_uri()

    target: Path = repo / "config.txt"
    target.write_text(
        "\n".join([api_key, bearer_header, pem_header, cred_uri]) + "\n",
        encoding="utf-8",
    )
    _run_git(repo, "add", "config.txt")

    result: subprocess.CompletedProcess[str] = _run_scanner(repo, scope="pre-report")

    assert result.returncode == 1
    lines: list[str] = result.stdout.strip().splitlines()
    assert len(lines) >= 4
    assert all(line.endswith(":[REDACTED]") for line in lines)

    detected_rules: set[str] = {line.split(":")[2] for line in lines}
    assert "openai_api_key" in detected_rules
    assert "bearer_auth_header" in detected_rules
    assert "pem_private_key" in detected_rules
    assert "credentialed_uri" in detected_rules

    combined_output: str = result.stdout + result.stderr
    for sensitive in (api_key, bearer_token, pem_header, cred_uri, uri_password):
        assert sensitive not in combined_output


def test_pre_report_skips_non_template_env_files_without_opening(tmp_path: Path) -> None:
    """Pre-report scope skips non-template ``.env*`` files without opening them."""
    repo: Path = _init_temp_repo(tmp_path / "skip_env_repo")
    secret_value: str = _synthetic_api_key()

    tracked_env: Path = repo / ".env"
    tracked_env.write_text(f"API_KEY={secret_value}\n", encoding="utf-8")
    _run_git(repo, "add", ".env")

    untracked_env: Path = repo / ".env.local"
    untracked_env.write_text(f"LOCAL_KEY={secret_value}\n", encoding="utf-8")

    clean_file: Path = repo / "README.txt"
    clean_file.write_text("No secrets here.\n", encoding="utf-8")
    _run_git(repo, "add", "README.txt")

    os.chmod(tracked_env, 0o000)
    os.chmod(untracked_env, 0o000)
    try:
        result: subprocess.CompletedProcess[str] = _run_scanner(repo, scope="pre-report")
    finally:
        os.chmod(tracked_env, 0o600)
        os.chmod(untracked_env, 0o600)

    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""


def test_pre_report_rejects_symlink_pointing_outside_repo(tmp_path: Path) -> None:
    """Pre-report scope exits 2 when a tracked symlink escapes the repo root."""
    outside_file: Path = tmp_path / "outside.txt"
    outside_file.write_text("external content\n", encoding="utf-8")

    repo: Path = _init_temp_repo(tmp_path / "symlink_repo")
    escaping_link: Path = repo / "escape.txt"
    escaping_link.symlink_to(outside_file)
    _run_git(repo, "add", "escape.txt")

    result: subprocess.CompletedProcess[str] = _run_scanner(repo, scope="pre-report")

    assert result.returncode == 2
    assert result.stdout == ""
    assert "escapes repository root" in result.stderr


def test_json_output_format_returns_structured_output_without_leakage(
    tmp_path: Path,
) -> None:
    """JSON format emits valid structured findings with zero secret leakage."""
    repo: Path = _init_temp_repo(tmp_path / "json_repo")
    api_key: str = _synthetic_api_key()
    cred_uri, uri_password = _synthetic_credentialed_uri()

    target: Path = repo / "secrets.txt"
    target.write_text(f"token={api_key}\nurl={cred_uri}\n", encoding="utf-8")
    _run_git(repo, "add", "secrets.txt")

    result: subprocess.CompletedProcess[str] = _run_scanner(
        repo,
        scope="pre-report",
        output_format="json",
    )

    assert result.returncode == 1
    assert result.stderr == ""

    payload: dict[str, object] = json.loads(result.stdout)
    assert payload["scope"] == "pre-report"
    assert payload["status"] == "findings"
    assert payload["finding_count"] == 2

    findings_obj: object = payload["findings"]
    assert isinstance(findings_obj, list)
    assert len(findings_obj) == 2

    rule_ids: set[str] = set()
    for entry in findings_obj:
        assert isinstance(entry, dict)
        assert entry["path"] == "secrets.txt"
        assert entry["match"] == "[REDACTED]"
        assert str(entry["formatted"]).endswith(":[REDACTED]")
        rule_ids.add(str(entry["rule_id"]))

    assert rule_ids == {"openai_api_key", "credentialed_uri"}
    assert api_key not in result.stdout
    assert cred_uri not in result.stdout
    assert uri_password not in result.stdout


def test_missing_git_binary_raises_scanner_error_and_exits_2(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Missing ``git`` raises ``ScannerError`` and returns CLI exit code 2."""
    repo: Path = _init_temp_repo(tmp_path / "missing_git_repo")
    module: _ScannerModule = _load_scanner_module()

    monkeypatch.setattr(shutil, "which", lambda _name: None)
    with pytest.raises(module.ScannerError, match="Git executable not found"):
        module.list_tracked_files(repo)

    cli_result: subprocess.CompletedProcess[str] = _run_scanner(
        repo,
        scope="boot",
        env={"PATH": ""},
    )
    assert cli_result.returncode == 2
    assert cli_result.stdout == ""
    assert "Git executable not found" in cli_result.stderr


def test_list_tracked_files_returns_sorted_tracked_paths_only(tmp_path: Path) -> None:
    """Hardened ``list_tracked_files`` preserves normal Git tracking behavior."""
    repo: Path = _init_temp_repo(tmp_path / "tracked_files_repo")
    (repo / "z_file.txt").write_text("z\n", encoding="utf-8")
    (repo / "a_file.txt").write_text("a\n", encoding="utf-8")
    (repo / "untracked.txt").write_text("u\n", encoding="utf-8")
    _run_git(repo, "add", "z_file.txt", "a_file.txt")

    module: _ScannerModule = _load_scanner_module()

    tracked: list[str] = module.list_tracked_files(repo)
    assert tracked == ["a_file.txt", "z_file.txt"]
