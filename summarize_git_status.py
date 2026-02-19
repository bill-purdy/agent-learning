"""
Summarize Git Status
More text here
A safe place to add text
"""

import subprocess

result = subprocess.run(
    ["git", "status", "--short"],
    capture_output=True,
    text=True
)

output = result.stdout.strip()
lines = output.splitlines()

buckets = {
    "untracked": [],
    "modified_unstaged": [],
    "modified_staged": [],
    "added": [],
    "deleted": [],
    # compound / high-signal states
    "added_then_deleted": [],
    "added_then_modified": [],
    "staged_then_modified": [],
    # additional states
    "other": []
}

def classify_status(x, y):
    # Added
    if x == "A" and y == " ":
        return "added"

    # Added then modified
    if x == "A" and y == "M":
        return "added_then_modified"

    # Added then deleted (abandoned)
    if x == "A" and y == "D":
        return "added_then_deleted"

    # Modified staged
    if x == "M" and y == " ":
        return "modified_staged"

    # Modified unstaged
    if x == " " and y == "M":
        return "modified_unstaged"

    # Staged then modified again
    if x == "M" and y == "M":
        return "staged_then_modified"

    # Deleted (staged or unstaged)
    if y == "D" or x == "D":
        return "deleted"

    # Fallback
    return "other"
    
def test_classify_status():
    print("Running classify_status tests...")
    assert classify_status("A", " ") == "added"
    assert classify_status("A", "M") == "added_then_modified"
    assert classify_status("A", "D") == "added_then_deleted"
    assert classify_status("M", " ") == "modified_staged"
    assert classify_status(" ", "M") == "modified_unstaged"
    assert classify_status("M", "M") == "staged_then_modified"
    assert classify_status(" ", "D") == "deleted"
    assert classify_status("D", " ") == "deleted"
    print("All tests passed!\n")
    
for line in lines:
    if line.startswith("??"):
        path = line[3:]
        buckets["untracked"].append(path)
        continue

    x = line[0]
    y = line[1]
    path = line[3:]

    bucket = classify_status(x, y)
    buckets[bucket].append(path)

print("\nRAW DATA:\n")

print(output)
print("\nSUMMARY:\n")

for category, files in buckets.items():
    if not files:
        continue

    labels = {
        "untracked": "Untracked files",
        "added": "New files staged",
        "modified_staged": "Modified files staged",
        "modified_unstaged": "Modified files (not staged)",
        "deleted": "Deleted files",
        "added_then_deleted": "Files added then deleted (abandoned)",
        "added_then_modified": "New files edited after staging",
        "staged_then_modified": "Staged files modified again",
        "other": "Other changes"
    }

    print(f"{labels[category]} ({len(files)}):")

    for f in files:
        print(f"  - {f}")

    print()
    
    print("Warnings:\n")

warnings = []

# Warning 1: added then deleted
if buckets["added_then_deleted"]:
    warnings.append(
        "You created and deleted file(s) before committing. "
        "These will not be included in a commit."
    )

# Warning 2: nothing staged
staged_buckets = (
    buckets["added"]
    + buckets["modified_staged"]
)

if not staged_buckets and lines:
    warnings.append(
        "You have changes, but nothing is staged. "
        "Did you forget to run 'git add'?"
    )

# Warning 3: staged then modified again
if buckets["staged_then_modified"]:
    warnings.append(
        "Some files were staged and then modified again. "
        "The committed version will not include the latest edits."
    )

# Print warnings (if any)
if not warnings:
    print("No warnings detected.\n")
else:
    for w in warnings:
        print(f"- {w}")
    print()
    
def main():
    test_classify_status()

    for line in lines:
        if line.startswith("??"):
            path = line[3:]
            buckets["untracked"].append(path)
            continue

        x = line[0]
        y = line[1]
        path = line[3:]

        bucket = classify_status(x, y)
        buckets[bucket].append(path)

    print("\nRAW DATA:\n")
    print(output)

    print("\nSUMMARY:\n")

    labels = {
        "untracked": "Untracked files",
        "added": "New files staged",
        "modified_staged": "Modified files staged",
        "modified_unstaged": "Modified files (not staged)",
        "deleted": "Deleted files",
        "added_then_deleted": "Files added then deleted (abandoned)",
        "added_then_modified": "New files edited after staging",
        "staged_then_modified": "Staged files modified again",
        "other": "Other changes"
    }

    for category, files in buckets.items():
        if not files:
            continue

        print(f"{labels[category]} ({len(files)}):")
        for f in files:
            print(f"  - {f}")
        print()

    print("Warnings:\n")

    warnings = []

    if buckets["added_then_deleted"]:
        warnings.append(
            "You created and deleted file(s) before committing."
        )

    staged = buckets["added"] + buckets["modified_staged"]
    if not staged and lines:
        warnings.append(
            "You have changes, but nothing is staged."
        )

    if buckets["staged_then_modified"]:
        warnings.append(
            "Some staged files were modified again."
        )

    if not warnings:
        print("No warnings detected.\n")
    else:
        for w in warnings:
            print(f"- {w}")
    
if __name__ == "__main__":
    main()

