"""
Minimal Agent v2:
Observes real git status and proposes a commit message
just an extra line here...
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
    Infers a human-readable commit message from git status.
    """
    if not status:
        return "No changes detected"

    lines = status.splitlines()

    added = []
    modified = []
    deleted = []

    for line in lines:
        code = line[:2]
        filename = line[3:]

        if code == "??":
            added.append(filename)
        elif "M" in code:
            modified.append(filename)
        elif "D" in code:
            deleted.append(filename)

    parts = []

    if added:
        parts.append(f"Add {len(added)} file(s)")
    if modified:
        parts.append(f"Update {len(modified)} file(s)")
    if deleted:
        parts.append(f"Remove {len(deleted)} file(s)")

    return " and ".join(parts)


def main():
    status = read_git_status()
    proposal = propose_commit_message(status)

    print("Observed git status:")
    print(status or "(clean working tree)")
    print("\nProposed commit message:")
    print(proposal)


if __name__ == "__main__":
    main()