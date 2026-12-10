"""Install the skills in this checkout and check an existing installation."""

import argparse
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


def compare(source, expected, destination, installed):
    differences = {}
    for path, kind in expected.items():
        installed_kind = installed.get(path)
        if installed_kind is None:
            differences[path] = "Missing"
        elif kind != installed_kind:
            differences[path] = "Conflict"
        elif kind == "file" and (source / path).read_bytes() != (destination / path).read_bytes():
            differences[path] = "Changed"

    for path in installed.keys() - expected.keys():
        differences[path] = "Extra"
    return differences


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


def report(differences):
    for path, status in sorted(differences.items()):
        print(f"{status:8} {path.as_posix()}")


def run(command, source, destination):
    if source.is_relative_to(destination) or destination.is_relative_to(source):
        raise ValueError("The destination and repository skills directory must not overlap.")
    if path_kind(destination) not in {None, "directory"}:
        raise ValueError(f"The destination must be a directory: {destination}")

    names, expected = repository_skills(source)
    installed = {}
    for name in names:
        collect_tree(destination, Path(name), installed)
    differences = compare(source, expected, destination, installed)

    if not differences:
        print(f"All {len(names)} skills are up to date in {destination}.")
        return 0

    if command == "check":
        print(f"Skill differences in {destination}:")
        report(differences)
        return 1

    conflicts = {path: status for path, status in differences.items() if status == "Conflict"}
    if conflicts:
        print(f"Resolve these path conflicts before installing to {destination}:")
        report(conflicts)
        return 1

    for path, kind in expected.items():
        if differences.get(path) not in {"Missing", "Changed"}:
            continue
        if kind == "directory":
            (destination / path).mkdir(parents=True, exist_ok=True)
        else:
            copy_file(source / path, destination / path)

    print(f"Installed repository files for {len(names)} skills in {destination}.")
    extras = {path: status for path, status in differences.items() if status == "Extra"}
    if extras:
        print("Kept these extra local entries:")
        report(extras)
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
    sys.exit(main())
