"""Install the skills in this checkout and check an existing installation."""

import argparse
from difflib import unified_diff
from io import StringIO
from itertools import groupby
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile


SOURCE = Path(__file__).resolve().parent / "skills"


def path_kind(path):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return None

    # Junctions, like symlinks, can redirect writes outside a skill folder.
    if stat.S_ISLNK(info.st_mode) or (
        getattr(info, "st_reparse_tag", 0)
        == getattr(stat, "IO_REPARSE_TAG_MOUNT_POINT", -1)
    ):
        return "link"
    if stat.S_ISDIR(info.st_mode):
        return "directory"
    if stat.S_ISREG(info.st_mode):
        return "file"
    return "unsupported"


def collect_tree(root, relative, entries):
    path = root / relative
    kind = path_kind(path)
    if kind is None:
        return

    entries[relative] = kind
    if kind == "directory":
        for child in sorted(path.iterdir()):
            collect_tree(root, relative / child.name, entries)


def repository_skills(source):
    names = []
    entries = {}
    for skill in sorted(source.iterdir()):
        if path_kind(skill) == "file":
            continue
        if path_kind(skill) != "directory" or path_kind(skill / "SKILL.md") != "file":
            raise ValueError(f"{skill} must be a skill directory with a regular SKILL.md")
        names.append(skill.name)
        collect_tree(source, Path(skill.name), entries)

    if not names:
        raise ValueError(f"No skills found in {source}")
    for path, kind in entries.items():
        if kind not in {"directory", "file"}:
            raise ValueError(f"Unsupported repository entry: {source / path}")
    return names, entries


def decode_text(contents):
    try:
        text = contents.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return text if "\0" not in text else None


def describe_file(path, before, after):
    after_text = decode_text(after)
    if before == after:
        if after_text is None:
            return f"{len(after):,} bytes", []
        return f"{len(after_text):,} chars", []

    before_bytes = before or b""
    before_text = decode_text(before_bytes)
    if before_text is None or after_text is None:
        delta = len(after) - len(before_bytes)
        sizes = f"{len(before_bytes):,} -> {len(after):,} bytes ({delta:+,})"
        return f"{sizes}, binary or non-UTF-8", []

    delta = len(after_text) - len(before_text)
    sizes = f"{len(before_text):,} -> {len(after_text):,} chars ({delta:+,})"
    name = path.as_posix()
    diff = list(
        unified_diff(
            StringIO(before_text, newline=None).readlines(),
            StringIO(after_text, newline=None).readlines(),
            "/dev/null" if before is None else f"installed/{name}",
            f"repository/{name}",
        )
    )
    if not diff:
        detail = f"{sizes}, line endings differ" if before is not None else sizes
        return detail, []

    added = sum(line.startswith("+") for line in diff[2:])
    removed = sum(line.startswith("-") for line in diff[2:])
    return f"{sizes}, +{added}/-{removed} lines", diff


def compare(source, expected, destination, installed):
    differences = {}
    details = {}
    for path, kind in expected.items():
        installed_kind = installed.get(path)
        if installed_kind is None:
            differences[path] = "Missing"
        elif kind != installed_kind:
            differences[path] = "Conflict"
            details[path] = (f"installed {installed_kind}, repository {kind}", [])
            continue

        if kind == "file":
            before = (destination / path).read_bytes() if installed_kind else None
            after = (source / path).read_bytes()
            if before is not None and before != after:
                differences[path] = "Changed"
            details[path] = describe_file(path, before, after)

    for path in installed.keys() - expected.keys():
        differences[path] = "Extra"
    return differences, details


def copy_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    # Copy beside the destination so each update can be published by atomic rename.
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as handle:
        temporary = Path(handle.name)
    try:
        shutil.copy2(source, temporary)
        os.replace(temporary, destination)
    finally:
        temporary.unlink(missing_ok=True)


def report(destination, differences, details, *, installed=False):
    print(f"Skills in {destination}")
    installed_status = {"Missing": "Added", "Changed": "Updated", "Extra": "Kept"}
    paths = sorted(differences.keys() | details.keys())
    for skill, skill_paths in groupby(paths, key=lambda path: path.parts[0]):
        print(f"\n{skill}")
        for path in skill_paths:
            status = differences.get(path, "Match")
            if installed:
                status = installed_status.get(status, status)
            relative = path.relative_to(skill).as_posix()
            name = "(skill folder)" if relative == "." else relative
            detail, diff = details.get(path, ("", []))
            suffix = f" ({detail})" if detail else ""
            print(f"  {status:8} {name}{suffix}")
            for line in diff:
                print("    " + line.removesuffix("\n"))
                if not line.endswith("\n"):
                    print(r"    \ No newline at end of file")
    print()


def run(command, source, destination):
    if source.is_relative_to(destination) or destination.is_relative_to(source):
        raise ValueError("The destination and repository skills directory must not overlap.")
    if path_kind(destination) not in {None, "directory"}:
        raise ValueError(f"The destination must be a directory: {destination}")

    names, expected = repository_skills(source)
    installed = {}
    for name in names:
        collect_tree(destination, Path(name), installed)
    differences, details = compare(source, expected, destination, installed)

    if command == "check":
        report(destination, differences, details)
        if differences:
            print("The installation differs from the repository.")
            return 1
        print(f"All {len(names)} skills are up to date.")
        return 0

    if "Conflict" in differences.values():
        report(destination, differences, details)
        print("Resolve the path conflicts before installing.")
        return 1

    for path, kind in expected.items():
        if differences.get(path) not in {"Missing", "Changed"}:
            continue
        if kind == "directory":
            (destination / path).mkdir(parents=True, exist_ok=True)
        else:
            copy_file(source / path, destination / path)

    report(destination, differences, details, installed=True)
    print(f"Repository files are up to date for all {len(names)} skills.")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("install", "check"))
    parser.add_argument(
        "--dest", type=Path, help="Override the install directory (default: ~/.agents/skills)"
    )
    args = parser.parse_args()
    try:
        destination = args.dest if args.dest is not None else Path.home() / ".agents" / "skills"
        return run(args.command, SOURCE, destination.expanduser().resolve())
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
