import shutil
import subprocess
from typing import Dict, Any, Optional
from src.security.paths import enforce_allowed_path


def _run_git(args: list, cwd: str) -> subprocess.CompletedProcess:
    git_bin = shutil.which("git") or "git"
    return subprocess.run(
        [git_bin] + args,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )


def git_status(path: str) -> Dict[str, Any]:
    """
    READ-ONLY GIT TOOL.
    Returns working tree git status for a repository.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Path '{path}' not found"}

    res = _run_git(["status", "--porcelain", "-b"], str(target))
    if res.returncode != 0:
        return {"error_code": "GIT_ERROR", "message": res.stderr.strip() or "Not a git repository"}

    lines = res.stdout.splitlines()
    branch_line = lines[0] if lines else "## No branch"
    file_changes = lines[1:] if len(lines) > 1 else []

    return {
        "repository": str(target),
        "branch_summary": branch_line.lstrip("# "),
        "changes": file_changes,
        "clean": len(file_changes) == 0,
        "raw_status": res.stdout.strip()
    }


def git_diff(path: str, stat_only: bool = False) -> Dict[str, Any]:
    """
    READ-ONLY GIT TOOL.
    Generates unified diff or diff statistics for unstaged and staged changes in a repository.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Path '{path}' not found"}

    args = ["diff", "--stat"] if stat_only else ["diff"]
    res = _run_git(args, str(target))
    if res.returncode != 0:
        return {"error_code": "GIT_ERROR", "message": res.stderr.strip()}

    return {
        "repository": str(target),
        "stat_only": stat_only,
        "diff": res.stdout
    }


def git_log(path: str, max_count: int = 10) -> Dict[str, Any]:
    """
    READ-ONLY GIT TOOL.
    Retrieves commit history log summary for a repository.
    """
    target = enforce_allowed_path(path)
    if not target.exists():
        return {"error_code": "PATH_NOT_FOUND", "message": f"Path '{path}' not found"}

    format_str = "%H|%an|%ad|%s"
    res = _run_git(["log", f"-n{max_count}", f"--pretty=format:{format_str}", "--date=iso"], str(target))
    if res.returncode != 0:
        return {"error_code": "GIT_ERROR", "message": res.stderr.strip()}

    commits = []
    for line in res.stdout.splitlines():
        parts = line.split("|", 3)
        if len(parts) == 4:
            commits.append({
                "commit": parts[0],
                "author": parts[1],
                "date": parts[2],
                "subject": parts[3]
            })

    return {
        "repository": str(target),
        "commits": commits,
        "count": len(commits)
    }


def git_branch(path: str) -> Dict[str, Any]:
    """
    READ-ONLY GIT TOOL.
    Lists local git branches and identifies active branch.
    """
    target = enforce_allowed_path(path)
    res = _run_git(["branch", "-a"], str(target))
    if res.returncode != 0:
        return {"error_code": "GIT_ERROR", "message": res.stderr.strip()}

    branches = []
    current_branch = None
    for line in res.stdout.splitlines():
        clean = line.strip()
        if clean.startswith("*"):
            current_branch = clean.lstrip("* ").strip()
            branches.append(current_branch)
        else:
            branches.append(clean)

    return {
        "repository": str(target),
        "current_branch": current_branch,
        "branches": branches
    }


def git_commit(path: str, message: str, add_all: bool = False) -> Dict[str, Any]:
    """
    WRITE GIT OPERATION.
    Creates a new git commit with message. If add_all=True, runs git add -A before committing.
    """
    target = enforce_allowed_path(path)
    if add_all:
        add_res = _run_git(["add", "-A"], str(target))
        if add_res.returncode != 0:
            return {"error_code": "GIT_ERROR", "message": f"Git add failed: {add_res.stderr}"}

    res = _run_git(["commit", "-m", message], str(target))
    if res.returncode != 0:
        return {"error_code": "GIT_ERROR", "message": res.stderr.strip()}

    return {
        "success": True,
        "repository": str(target),
        "message": message,
        "output": res.stdout.strip()
    }
