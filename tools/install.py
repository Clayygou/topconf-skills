"""Install or update the skills in an assistant's skill directory, backing up replaced copies."""
import argparse
import hashlib
import shutil
import sys
from datetime import datetime
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "skills"
IGNORE = shutil.ignore_patterns("__pycache__")


def contents(folder):
    """Map relative paths to digests, ignoring line-ending differences and caches."""
    return {path.relative_to(folder).as_posix():
            hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
            for path in folder.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts}


def compare(source, target):
    states = {}
    for skill in sorted(path for path in source.iterdir() if (path / "SKILL.md").is_file()):
        installed = target / skill.name
        if not installed.exists():
            states[skill.name] = "missing"
        else:
            states[skill.name] = ("current" if installed.is_dir()
                                  and contents(skill) == contents(installed) else "different")
    return states


def install(source, target, backups):
    states = compare(source, target)
    target.mkdir(parents=True, exist_ok=True)
    backup = backups / datetime.now().strftime("topconf_%Y%m%d_%H%M%S_%f")
    for name, state in states.items():
        if state == "current":
            continue
        installed = target / name
        if state == "different":
            backup.mkdir(parents=True, exist_ok=True)
            shutil.move(str(installed), str(backup / name))
        try:
            shutil.copytree(source / name, installed, ignore=IGNORE)
        except OSError:
            shutil.rmtree(installed, ignore_errors=True)
            if state == "different":
                shutil.move(str(backup / name), str(installed))
            raise
    return states, backup if backup.exists() else None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=Path.home() / ".claude" / "skills")
    parser.add_argument("--backups", type=Path, help="Default: skills_backup next to the target")
    parser.add_argument("--check", action="store_true", help="Report differences, change nothing")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        # Legacy code pages such as GBK cannot print every character in a path.
        sys.stdout.reconfigure(errors="backslashreplace")
    target = args.target.expanduser().resolve()
    if target == SOURCE:
        parser.error("The target is this repository's own skills directory")
    if args.check:
        states, backup = compare(SOURCE, target), None
    else:
        backups = (args.backups or target.parent / "skills_backup").expanduser().resolve()
        if backups == target or target in backups.parents:
            parser.error("Keep backups outside the skill directory")
        states, backup = install(SOURCE, target, backups)
    for name, state in states.items():
        if state != "current":
            print(f"{name}: {state if args.check else 'installed' if state == 'missing' else 'updated'}")
    changed = sum(state != "current" for state in states.values())
    print(f"{len(states)} skills, {changed} {'need updating' if args.check else 'changed'} in {target}")
    if backup:
        print(f"Previous copies: {backup}")
    return int(args.check and changed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
