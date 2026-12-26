#!/usr/bin/env python3
"""Cross-platform helper to invoke GPT-6.3 Astra Senior Reviewer strictly read-only via Codex CLI.

Works identically on Linux, macOS, and Windows 11 with Python 3.9+ (stdlib only).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_MODEL = "gpt-6.3-astra"
DEFAULT_EFFORT = "xhigh"
SESSION_ID_RE = re.compile(r"session\s+id\s*:\s*([0-9a-fA-F-]+)")


def _find_codex() -> str | None:
    return shutil.which("codex")


def _git_status_porcelain(repo: Path) -> tuple[bool, str]:
    git = shutil.which("git")
    if not git or not (repo / ".git").exists():
        return False, ""
    proc = subprocess.run(
        [git, "-C", str(repo), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode == 0, proc.stdout


def cmd_preflight(args: argparse.Namespace) -> int:
    repo = Path(args.repo).expanduser().resolve()
    codex = _find_codex()
    codex_version = None
    if codex:
        ver_proc = subprocess.run([codex, "--version"], capture_output=True, text=True, check=False)
        if ver_proc.returncode == 0:
            codex_version = (ver_proc.stdout or ver_proc.stderr).strip()

    is_git, status_out = _git_status_porcelain(repo)
    payload = {
        "repo": str(repo),
        "repo_exists": repo.is_dir(),
        "is_git_repo": is_git,
        "git_clean": is_git and (status_out.strip() == ""),
        "codex_available": codex is not None,
        "codex_path": codex,
        "codex_version": codex_version,
        "default_model": args.model,
        "default_effort": args.effort,
        "sandbox_mode": "read-only",
    }
    print(json.dumps(payload, indent=2))
    return 0 if (payload["repo_exists"] and payload["codex_available"]) else 2


def _build_start_cmd(codex: str, args: argparse.Namespace, out_path: Path) -> list[str]:
    return [
        codex,
        "exec",
        "-m",
        args.model,
        "--effort",
        args.effort,
        "-c",
        'approval_policy="never"',
        "-s",
        "read-only",
        "-o",
        str(out_path),
        "-",
    ]


def _build_resume_cmd(
    codex: str, args: argparse.Namespace, thread_id: str, out_path: Path
) -> list[str]:
    return [
        codex,
        "exec",
        "resume",
        thread_id,
        "-m",
        args.model,
        "--effort",
        args.effort,
        "-c",
        'approval_policy="never"',
        "-o",
        str(out_path),
        "-",
    ]


def _run_codex(
    cmd: list[str],
    repo: Path,
    prompt_text: str,
    out_path: Path,
    thread_file: Path | None,
    log_path: Path | None,
    print_cmd: bool,
) -> int:
    if print_cmd:
        print(json.dumps({"cwd": str(repo), "cmd": cmd, "out": str(out_path)}, indent=2))
        return 0

    out_path.parent.mkdir(parents=True, exist_ok=True)
    _, before_status = _git_status_porcelain(repo)

    proc = subprocess.run(
        cmd,
        cwd=str(repo),
        input=prompt_text,
        capture_output=True,
        text=True,
        check=False,
    )

    combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(combined, encoding="utf-8")

    match = SESSION_ID_RE.search(combined)
    session_id = match.group(1) if match else None
    if session_id and thread_file is not None:
        thread_file.parent.mkdir(parents=True, exist_ok=True)
        thread_file.write_text(session_id + "\n", encoding="utf-8")

    _, after_status = _git_status_porcelain(repo)
    repo_mutated = before_status != after_status

    verdict = None
    if out_path.is_file():
        for line in out_path.read_text(encoding="utf-8", errors="replace").splitlines():
            stripped = line.strip()
            if stripped:
                verdict = stripped
                break

    summary = {
        "exit_code": proc.returncode,
        "session_id": session_id,
        "output_file": str(out_path),
        "verdict_headline": verdict,
        "repo_mutated": repo_mutated,
    }
    print(json.dumps(summary, indent=2))

    if repo_mutated:
        print(
            "ERROR: Repository git status changed during read-only Senior Review!",
            file=sys.stderr,
        )
        return 3
    if proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr[-2000:], file=sys.stderr)
        return proc.returncode
    return 0


def cmd_start(args: argparse.Namespace) -> int:
    repo = Path(args.repo).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    thread_file = Path(args.thread_file).expanduser().resolve() if args.thread_file else None
    log_path = Path(args.log).expanduser().resolve() if args.log else None

    codex = _find_codex()
    if not codex and not args.print_cmd:
        print("ERROR: `codex` CLI not found in PATH. Run `preflight` for details.", file=sys.stderr)
        return 2
    codex_bin = codex or "codex"

    prompt_text = Path(args.prompt_file).expanduser().read_text(encoding="utf-8")
    cmd = _build_start_cmd(codex_bin, args, out_path)
    return _run_codex(cmd, repo, prompt_text, out_path, thread_file, log_path, args.print_cmd)


def cmd_resume(args: argparse.Namespace) -> int:
    repo = Path(args.repo).expanduser().resolve()
    out_path = Path(args.out).expanduser().resolve()
    log_path = Path(args.log).expanduser().resolve() if args.log else None

    thread_id = (args.thread_id or "").strip()
    thread_file = Path(args.thread_file).expanduser().resolve() if args.thread_file else None
    if not thread_id and thread_file is not None and thread_file.is_file():
        thread_id = thread_file.read_text(encoding="utf-8").strip()
    if not thread_id:
        print("ERROR: Provide --thread-id or an existing --thread-file.", file=sys.stderr)
        return 2

    codex = _find_codex()
    if not codex and not args.print_cmd:
        print("ERROR: `codex` CLI not found in PATH. Run `preflight` for details.", file=sys.stderr)
        return 2
    codex_bin = codex or "codex"

    prompt_text = Path(args.prompt_file).expanduser().read_text(encoding="utf-8")
    cmd = _build_resume_cmd(codex_bin, args, thread_id, out_path)
    return _run_codex(cmd, repo, prompt_text, out_path, thread_file, log_path, args.print_cmd)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Invoke GPT-6.3 Astra Senior Reviewer strictly read-only via Codex CLI."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pre = sub.add_parser("preflight", help="Check codex CLI availability and target repo status")
    p_pre.add_argument("--repo", default=".", help="Target repository or worktree path")
    p_pre.add_argument("--model", default=DEFAULT_MODEL)
    p_pre.add_argument("--effort", default=DEFAULT_EFFORT)
    p_pre.set_defaults(func=cmd_preflight)

    for name, fn in (("start", cmd_start), ("resume", cmd_resume)):
        p = sub.add_parser(name, help=f"{name.capitalize()} a read-only Senior Reviewer thread")
        p.add_argument("--repo", required=True, help="Target repository or worktree path")
        p.add_argument("--prompt-file", required=True, help="Path to markdown/text review prompt")
        p.add_argument("--out", required=True, help="Output path for Senior Reviewer verdict markdown")
        p.add_argument("--thread-file", help="Path to save (start) or read (resume) Astra thread_id")
        if name == "resume":
            p.add_argument("--thread-id", help="Explicit Astra session/thread ID to resume")
        p.add_argument("--log", help="Optional path to store raw codex stdout/stderr")
        p.add_argument("--model", default=DEFAULT_MODEL)
        p.add_argument("--effort", default=DEFAULT_EFFORT)
        p.add_argument(
            "--print-cmd",
            action="store_true",
            help="Print resolved command JSON without executing codex",
        )
        p.set_defaults(func=fn)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
