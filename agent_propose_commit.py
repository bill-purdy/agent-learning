"""
Minimal Agent v2:
Observes real git status and proposes a commit message
"""

import subprocess


def read_git_status():
    """
    Calls `git status --short` and returns the output as text.
    """
    result = subprocess.run(
        ["git", "status", "--short"],
        capture_output=True,
        text=True
    )
    return result.stdout.strip()


def propose_commit_message(status):
    """
    Simple reasoning step based on repo state.
    """
    if not status:
        return "No changes detected"

    lines = status.splitlines()
    file_count = len(lines)

    return f"Update {file_count} file(s)"


def main():
    status = read_git_status()
    proposal = propose_commit_message(status)

    print("Observed git status:")
    print(status or "(clean working tree)")
    print("\nProposed commit message:")
    print(proposal)


if __name__ == "__main__":
    main()