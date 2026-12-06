#!/usr/bin/env python3
"""Validate the documented skills, then run skill-local validators."""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
SECTIONS = ("🚀 Workflow skills", "🧰 Supporting skills")
INSTALL_COMMAND = "npx skills add HenryQW/skills"
SKILL_HEADING = re.compile(r"#### \[(?:\S+ )?`([^`]+)`\]\(([^)]+)\)")
INSTALL_SECTION = re.compile(r"^##\s+(?:\S+ )?Installation\s*$")


class InventoryError(ValueError):
    """The repository inventory contract is invalid."""


def discover_skills(root: Path) -> dict[str, Path]:
    skills = {path.parent.name: path.parent for path in root.glob("*/SKILL.md")}
    if not skills:
        raise InventoryError("no skills discovered")
    for name, skill_dir in skills.items():
        metadata = [
            path
            for path in skill_dir.rglob("openai.yaml")
            if path.parent.name == "agents"
        ]
        if metadata != [skill_dir / "agents" / "openai.yaml"]:
            raise InventoryError(f"{name}: expected exactly one metadata file at agents/openai.yaml")
    return skills


def introduction(lines: list[str], start: int) -> str:
    parts = []
    for line in lines[start:]:
        if line.startswith("#") or (parts and not line.strip()):
            break
        if line.strip():
            parts.append(line.strip())
    return " ".join(parts)


def read_inventory(text: str) -> list[tuple[str, str]]:
    lines = text.splitlines()
    sections = [index for index, line in enumerate(lines) if line.startswith("## ")]
    if not sections or not INSTALL_SECTION.fullmatch(lines[sections[0]]):
        raise InventoryError("the first README section must be Installation")
    install_end = sections[1] if len(sections) > 1 else len(lines)
    install_commands = [line for line in lines if re.search(r"\bnpx\s+skills\s+add\b", line)]
    if install_commands != [INSTALL_COMMAND] or INSTALL_COMMAND not in lines[sections[0] : install_end]:
        raise InventoryError("expected one canonical all-skills command in Installation")

    documented: list[tuple[str, str]] = []
    for title in SECTIONS:
        heading = f"### {title}"
        indexes = [index for index, line in enumerate(lines) if line == heading]
        if len(indexes) != 1:
            raise InventoryError(
                f"expected one {heading} section, found {len(indexes)}"
            )
        section = lines[indexes[0] + 1 :]
        next_heading = next(
            (i for i, line in enumerate(section) if line.startswith("### ")),
            len(section),
        )
        section = section[:next_heading]

        names: list[str] = []
        for index, line in enumerate(section):
            if re.match(r"^\s*\|\s*(?:`?skill`?|name)\s*\|", line, re.IGNORECASE):
                raise InventoryError(f"{title}: use linked headings for the skill inventory")
            if re.match(r"^\s*(?:- )?(?:last )?updated:\s*\d{4}-\d{2}-\d{2}", line.replace("*", ""), re.IGNORECASE):
                raise InventoryError(f"{title}: omit skill introduction update timestamps")
            match = SKILL_HEADING.fullmatch(line)
            if not match:
                continue
            name, target = match.groups()
            if target != f"{name}/":
                raise InventoryError(f"{name}: skill heading must link to {name}/")
            intro = introduction(section, index + 1)
            if not intro:
                raise InventoryError(f"{name}: missing introduction")
            names.append(name)
            documented.append((name, intro))
        if names != sorted(names, key=str.casefold):
            raise InventoryError(f"{title}: skills are not sorted A-Z by name")
    return documented


def validate_inventory(root: Path) -> dict[str, Path]:
    skills = discover_skills(root)
    rows = read_inventory((root / "README.md").read_text())
    names = [name for name, _ in rows]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise InventoryError(f"duplicate README skills: {', '.join(duplicates)}")
    intros = [intro for _, intro in rows]
    if len(set(intros)) != len(intros):
        raise InventoryError("duplicate README skill introductions")
    discovered = set(skills)
    documented = set(names)
    if discovered != documented:
        missing = sorted(discovered - documented)
        stale = sorted(documented - discovered)
        raise InventoryError(
            f"README inventory mismatch; missing={missing}, stale={stale}"
        )
    return skills


def unchanged_introductions(before: str, after: str, paths: list[str]) -> list[str]:
    lines = before.splitlines()
    old = {
        match.group(1): introduction(lines, index + 1)
        for index, line in enumerate(lines)
        if (match := SKILL_HEADING.fullmatch(line))
    }
    new = dict(read_inventory(after))
    changed = {path.split("/", 1)[0] for path in paths if "/" in path}
    return sorted(name for name in changed & old.keys() & new.keys() if old[name] == new[name])


def validate_readme_change(root: Path, base: str) -> None:
    def git(*args: str) -> str:
        return subprocess.check_output(("git", *args), cwd=root, text=True)

    previous = git("show", f"{base}:README.md")
    tracked = git("diff", "--name-only", "--no-renames", "-z", base, "--")
    untracked = git("ls-files", "--others", "--exclude-standard", "-z")
    paths = (tracked + untracked).split("\0")
    missing = unchanged_introductions(previous, (root / "README.md").read_text(), paths)
    if missing:
        raise InventoryError(f"revise the README introductions for changed skills: {', '.join(missing)}")


def run_validators(root: Path, skills: dict[str, Path]) -> int:
    for name, skill_dir in sorted(skills.items()):
        validator = skill_dir / "scripts" / "validate.py"
        if not validator.is_file():
            continue
        result = subprocess.run((sys.executable, str(validator)), cwd=root)
        if result.returncode:
            print(f"{name}: validator failed", file=sys.stderr)
            return result.returncode
    return 0


def fixture_readme(workflow: list[str], supporting: list[str]) -> str:
    def section(title: str, names: list[str]) -> str:
        entries = [
            f"#### [`{name}`]({name}/)\n\nFixture introduction for {name}." for name in names
        ]
        return "\n\n".join((f"### {title}", *entries))

    return (
        f"# Fixture\n\n## 📦 Installation\n\n```bash\n{INSTALL_COMMAND}\n```\n\n"
        f"## 🤖 What each skill automates\n\n{section(SECTIONS[0], workflow)}\n\n"
        f"{section(SECTIONS[1], supporting)}\n"
    )


def make_fixture(root: Path) -> None:
    for name in ("alpha", "beta", "gamma"):
        (root / name / "agents").mkdir(parents=True)
        (root / name / "SKILL.md").write_text(f"# {name}\n")
        (root / name / "agents" / "openai.yaml").write_text("interface: {}\n")
    (root / "README.md").write_text(fixture_readme(["alpha", "beta"], ["gamma"]))


def self_test() -> None:
    cases = {
        "missing skill introduction": lambda root: (root / "README.md").write_text(
            fixture_readme(["alpha", "beta"], [])
        ),
        "empty skill introduction": lambda root: (root / "README.md").write_text(
            (root / "README.md").read_text().replace("\n\nFixture introduction for alpha.", "", 1)
        ),
        "bad install command": lambda root: (root / "README.md").write_text(
            (root / "README.md")
            .read_text()
            .replace(INSTALL_COMMAND, "npx skills add wrong/repo", 1)
        ),
        "per-skill install command": lambda root: (root / "README.md").write_text(
            (root / "README.md").read_text() + "\nnpx skills add HenryQW/skills --skill alpha\n"
        ),
        "duplicate introduction": lambda root: (root / "README.md").write_text(
            (root / "README.md").read_text().replace("introduction for beta", "introduction for alpha")
        ),
        "duplicate metadata": lambda root: (
            (root / "alpha" / "duplicate" / "agents").mkdir(parents=True),
            (root / "alpha" / "duplicate" / "agents" / "openai.yaml").write_text(
                "interface: {}\n"
            ),
        ),
        "bold update timestamp": lambda root: (root / "README.md").write_text(
            (root / "README.md").read_text() + "\n**Last updated:** 2026-12-05\n"
        ),
        "sort drift": lambda root: (root / "README.md").write_text(
            fixture_readme(["beta", "alpha"], ["gamma"])
        ),
    }
    for name, mutate in cases.items():
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            make_fixture(root)
            validate_inventory(root)
            mutate(root)
            try:
                validate_inventory(root)
            except InventoryError:
                continue
            raise AssertionError(f"self-test did not reject {name}")

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        make_fixture(root)
        alpha_validator = root / "alpha" / "scripts" / "validate.py"
        alpha_validator.parent.mkdir()
        alpha_validator.write_text(
            "from pathlib import Path\nPath('alpha-ran').touch()\n"
        )
        stale = root / "stale" / "scripts"
        stale.mkdir(parents=True)
        (stale / "validate.py").write_text("raise SystemExit(9)\n")
        assert run_validators(root, validate_inventory(root)) == 0
        assert (root / "alpha-ran").is_file()

        delta = root / "delta"
        (delta / "agents").mkdir(parents=True)
        (delta / "SKILL.md").write_text("# delta\n")
        (delta / "agents" / "openai.yaml").write_text("interface: {}\n")
        (root / "README.md").write_text(
            fixture_readme(["alpha", "beta", "delta"], ["gamma"])
        )
        delta_validator = delta / "scripts" / "validate.py"
        delta_validator.parent.mkdir()
        delta_validator.write_text(
            "from pathlib import Path\nPath('delta-ran').touch()\n"
        )
        assert run_validators(root, validate_inventory(root)) == 0
        assert (root / "delta-ran").is_file()
        delta_validator.write_text("raise SystemExit(7)\n")
        assert run_validators(root, validate_inventory(root)) == 7

    before = fixture_readme(["alpha", "beta"], ["gamma"])
    after = before.replace("introduction for beta", "revised introduction for beta")
    paths = ["alpha/scripts/helper.py", "beta/SKILL.md", "unrelated/notes.md"]
    assert unchanged_introductions(before, after, paths) == ["alpha"]

    legacy = before.replace(INSTALL_COMMAND, "legacy install command")
    assert unchanged_introductions(legacy, after, paths) == ["alpha"]

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        make_fixture(root)
        (root / ".gitignore").write_text("ignored\n")

        def git(*args: str) -> None:
            subprocess.run(("git", *args), cwd=root, check=True)

        git("init", "-q")
        git("add", ".")
        git(
            "-c", "user.name=Fixture", "-c", "user.email=fixture@example.org",
            "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
            "commit", "-qm", "baseline",
        )
        (root / "beta" / "ignored").touch()
        validate_readme_change(root, "HEAD")
        (root / "alpha" / "new-file").touch()
        try:
            validate_readme_change(root, "HEAD")
        except InventoryError as error:
            assert str(error).endswith("changed skills: alpha"), error
        else:
            raise AssertionError("untracked skill change passed with a stale introduction")

    print(f"validate self-test ok: {len(cases) + 8} cases")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--self-test", action="store_true")
    modes.add_argument("--base-ref", help="check README introductions against this Git revision")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
        return 0
    try:
        skills = validate_inventory(ROOT)
        if args.base_ref:
            validate_readme_change(ROOT, args.base_ref)
    except (InventoryError, OSError, subprocess.CalledProcessError) as error:
        print(f"inventory validation failed: {error}", file=sys.stderr)
        return 1

    result = run_validators(ROOT, skills)
    if result:
        return result
    count = sum(
        (path / "scripts" / "validate.py").is_file() for path in skills.values()
    )
    print(f"validate ok: {count} skill validators across {len(skills)} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
