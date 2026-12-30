#!/usr/bin/env python3
"""sz-skills setup script — install repo skills into coding harness directories.

Run this after cloning on a new device:
    git clone https://github.com/stanley50z/sz-skills ~/sz-skills
    cd ~/sz-skills
    python setup.py

On Windows: creates NTFS junctions for link targets (no admin / developer-mode
required). On macOS / Linux: creates symlinks. ~/.agents/skills gets copies
instead of links so Codex does not namespace the resolved repo path.
"""

import argparse
import json
import os
import platform
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_DIR = REPO_ROOT / "skills"
GLOBAL_DIR = REPO_ROOT / "global"
HOME = Path.home()

# Repo-managed skill names that were intentionally retired. setup.py removes
# these from managed target roots so stale copies do not keep triggering.
RETIRED_SKILLS = [
    # Visual-design skills replaced by Anthropic frontend-design:
    "banner-design",
    "brand",
    "design",
    "design-system",
    "frontend-skill",
    "revealjs",
    "slides",
    "ui-styling",
    "ui-ux-pro-max",
    "browser-use",  # upstream browser-harness skill's former name
    "docker-expert",
    "find-skills",
    "gh-cli",  # agents use the gh CLI without a skill
    "graphify",
    "openwiki",  # dropped with the setup-git-repo Wiki steps
    "ketch",  # Pi-only; provided by the sz-pi-extensions package
    "pr-codex-review",  # retired personal skill
    "repo-visualizer",
    "search",  # renamed to council, which runs any task through the panel
    "restart-stale-docker",
    "supabase-postgres-best-practices",
    "t3code-file-links",  # file handoff now lives in global/AGENTS.md
    "teach",
    "to-questionnaire",
    "wait-what",
    "wizard",
    "writing-skills",  # replaced by vendored writing-for-agents (mattpocock/skills)
    "writing-great-skills",  # renamed upstream to writing-for-agents in v1.2
    # Superpowers development cycle, replaced by the mattpocock/skills v1.2 suite:
    "writing-plans",
    "executing-plans",
    "subagent-driven-development",
    "requesting-code-review",
    "receiving-code-review",
    "verification-before-completion",
    "brainstorming",           # replaced by grill-with-docs / wayfinder + to-spec
    "systematic-debugging",    # replaced by diagnosing-bugs
    "test-driven-development", # renamed to upstream `tdd`
    # Superpowers harness glue, dropped without replacement (harness-native
    # subagents/worktrees and the mattpocock cycle cover these roles):
    "using-superpowers",
    "dispatching-parallel-agents",
    "using-git-worktrees",
    "finishing-a-development-branch",
    "resolving-merge-conflicts",  # retired upstream in mattpocock/skills v1.3
]

# Directories where coding harnesses look for skills. Codex, Opencode and Pi all
# read ~/.agents/skills; Claude Code reads only ~/.claude/skills. Antigravity
# reads ~/.agents/skills through an entry in ANTIGRAVITY_SKILLS_CONFIG.
TARGET_ROOTS = [
    HOME / ".claude" / "skills",    # Claude Code
    HOME / ".agents" / "skills",     # OpenAI Codex, Opencode, Pi coding agent
]

# Antigravity's global skills.json. It found no skills linked into
# ~/.gemini/config/skills, so setup.py points it at the ~/.agents/skills copies
# using an absolute path because Antigravity does not expand ~ in manifests.
ANTIGRAVITY_SKILLS_CONFIG = HOME / ".gemini" / "config" / "skills.json"
LEGACY_ANTIGRAVITY_SKILLS_ENTRY = "~/.agents/skills"
ANTIGRAVITY_SKILLS_ENTRY = str(HOME / ".agents" / "skills")

# Codex names a skill sz-skills:<skill> when its folder resolves into this repo,
# so ~/.agents/skills gets real copies instead of links.
COPY_TARGET_ROOTS = [
    HOME / ".agents" / "skills",
]

# Roots setup.py installed into before Codex and Opencode read ~/.agents/skills.
# setup.py removes repo-managed skills from them so each skill has one source.
FORMER_TARGET_ROOTS = [
    HOME / ".codex" / "skills",
    HOME / ".config" / "opencode" / "skills",
]

# Global instruction files for harnesses that support user-level memory.
GLOBAL_INSTRUCTION_LINKS = [
    (GLOBAL_DIR / "AGENTS.md", HOME / ".codex" / "AGENTS.md"),
    (GLOBAL_DIR / "AGENTS.md", HOME / ".pi" / "agent" / "AGENTS.md"),
    (GLOBAL_DIR / "AGENTS.md", HOME / ".config" / "opencode" / "AGENTS.md"),
    (GLOBAL_DIR / "AGENTS.md", HOME / ".gemini" / "AGENTS.md"),  # Antigravity
    (GLOBAL_DIR / "CLAUDE.md", HOME / ".claude" / "CLAUDE.md"),
]

# Codex-only local plugin registration used for hook-based bootstrap. Skills are
# still installed through TARGET_ROOTS to avoid duplicated plugin skill names.
# Claude Code gets no plugin; it loads skills from ~/.claude/skills directly.
PLUGIN_NAME = "sz-skills"
PLUGIN_ID = f"{PLUGIN_NAME}@{PLUGIN_NAME}"
CODEX_HOOK_PLUGIN_DIR = ".codex-hook-plugin"
HOOKS_DIR = REPO_ROOT / "hooks"
GIT_HOOKS_DIR_NAME = "githooks"
CODEX_CONFIG_PATH = HOME / ".codex" / "config.toml"

# ── Colours (ANSI) ───────────────────────────────────────────────────────

def _cyan(s):   return f"\033[36m{s}\033[0m"
def _green(s):  return f"\033[32m{s}\033[0m"
def _yellow(s): return f"\033[33m{s}\033[0m"
def _red(s):    return f"\033[31m{s}\033[0m"

# ── Helpers ──────────────────────────────────────────────────────────────

def discover_skills() -> list[str]:
    """Return names of directories under skills/ that contain a SKILL.md."""
    if not SKILLS_DIR.is_dir():
        return []
    return sorted(
        d.name
        for d in SKILLS_DIR.iterdir()
        if d.is_dir() and (d / "SKILL.md").exists()
    )


def _is_link_or_junction(path: Path) -> bool:
    """Check if path is a symlink or NTFS junction."""
    if path.is_symlink():
        return True
    if platform.system() == "Windows":
        try:
            return bool(os.lstat(path).st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)
        except (OSError, AttributeError):
            pass
    return False


def _remove_existing_target(target: Path) -> None:
    if target.exists() or target.is_symlink() or _is_link_or_junction(target):
        if target.is_symlink():
            target.unlink()
        elif _is_link_or_junction(target):
            # Remove Windows junction without following into target contents
            os.rmdir(target)
        elif target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink()


def make_link(source: Path, target: Path):
    """Create a directory junction (Windows) or symlink (Unix) at target -> source."""
    _remove_existing_target(target)

    if platform.system() == "Windows":
        # NTFS junction — no admin required
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(target), str(source)],
            capture_output=True, check=True,
        )
    else:
        target.symlink_to(source)


def make_copy(source: Path, target: Path):
    """Copy a skill directory to target, replacing any existing target first."""
    _remove_existing_target(target)
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )


def make_file_link(source: Path, target: Path):
    """Create a file symlink at target -> source, falling back to a hard link on Windows."""
    if not source.is_file():
        raise FileNotFoundError(source)

    target.parent.mkdir(parents=True, exist_ok=True)
    _remove_existing_target(target)

    if platform.system() == "Windows":
        try:
            target.symlink_to(source)
        except OSError:
            os.link(source, target)
    else:
        target.symlink_to(source)


def _toml_literal(value: str) -> str:
    """Return a TOML literal string for paths we control."""
    if "'" in value:
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    return f"'{value}'"


def _path_key(path: Path) -> str:
    return os.path.normcase(str(path.resolve(strict=False)))


def resolve_github_username(explicit: str | None = None) -> str | None:
    """Resolve the GitHub username to include in installed instructions."""
    configured = explicit or os.environ.get("SZ_GITHUB_USERNAME")
    if configured:
        return configured
    try:
        result = subprocess.run(
            ["gh", "api", "user", "--jq", ".login"],
            capture_output=True,
            check=True,
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None
    return result.stdout.strip() or None


def _replace_or_append_toml_table(text: str, header: str, body_lines: list[str]) -> str:
    block_lines = [header, *body_lines]
    lines = text.splitlines()

    start = None
    for index, line in enumerate(lines):
        if line.strip() == header:
            start = index
            break

    if start is None:
        if lines and lines[-1].strip():
            lines.append("")
        lines.extend(block_lines)
        return "\n".join(lines) + "\n"

    end = start + 1
    while end < len(lines):
        if lines[end].startswith("["):
            break
        if not lines[end].strip():
            lookahead = end + 1
            while lookahead < len(lines) and not lines[lookahead].strip():
                lookahead += 1
            if lookahead == len(lines) or lines[lookahead].startswith("["):
                break
        end += 1

    lines[start:end] = block_lines
    return "\n".join(lines) + "\n"


def install_codex_plugin_config(
    *,
    config_path: Path = CODEX_CONFIG_PATH,
    repo_root: Path = REPO_ROOT,
) -> bool:
    """Register the hook-only Codex plugin package and enable it."""
    repo_root = repo_root.resolve()
    codex_plugin_root = (repo_root / CODEX_HOOK_PLUGIN_DIR).resolve()
    text = config_path.read_text(encoding="utf-8") if config_path.exists() else ""

    text = _replace_or_append_toml_table(
        text,
        f"[marketplaces.{PLUGIN_NAME}]",
        [
            'source_type = "local"',
            f"source = {_toml_literal(str(codex_plugin_root))}",
        ],
    )
    updated = _replace_or_append_toml_table(
        text,
        f'[plugins."{PLUGIN_ID}"]',
        ["enabled = true"],
    )

    if config_path.exists() and config_path.read_text(encoding="utf-8") == updated:
        return False

    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(updated, encoding="utf-8")
    return True


def sync_codex_hook_plugin_hooks(
    *,
    hooks_dir: Path = HOOKS_DIR,
    repo_root: Path = REPO_ROOT,
) -> int:
    """Mirror hook files from hooks/ into the Codex plugin package.

    hooks/ is the source of truth for every hook. The Codex plugin package keeps
    its own copy of the Codex-relevant files so the plugin stays self-contained;
    this sync (run from setup.py) is what keeps that copy up to date.
    """
    target_dir = repo_root / CODEX_HOOK_PLUGIN_DIR / "hooks"
    target_dir.mkdir(parents=True, exist_ok=True)

    wanted = {
        entry.name: entry
        for entry in hooks_dir.iterdir()
        if entry.is_file()
    }

    synced = 0
    for name, source in sorted(wanted.items()):
        target = target_dir / name
        if target.is_file() and target.read_bytes() == source.read_bytes():
            continue
        shutil.copy2(source, target)
        synced += 1
        print(f"  {_green(f'{target} <= {source}')}")
    for stale in target_dir.iterdir():
        if stale.is_file() and stale.name not in wanted:
            stale.unlink()
            synced += 1
            print(f"  {_yellow(f'Removed stale hook file: {stale}')}")
    return synced


def _install_claude_hook(settings_path: Path, event: str, matcher: str, script: Path) -> bool:
    """Register one Python hook in Claude settings, keeping other settings; False if already current.

    Any earlier entry for the same script, such as one written by another Python
    interpreter, is replaced in place so the hook never runs twice.
    """
    settings = json.loads(settings_path.read_text(encoding="utf-8")) if settings_path.exists() else {}
    command = f'"{sys.executable}" "{script}"'
    entry = {"matcher": matcher, "hooks": [
        {"type": "command", "command": command, "timeout": 10}
    ]}
    entries = settings.setdefault("hooks", {}).setdefault(event, [])
    script_arg = f'"{script}"'

    def runs_script(existing: dict) -> bool:
        return any(h.get("command", "").endswith(script_arg) for h in existing.get("hooks", []))

    updated = [e for e in entries if not runs_script(e)]
    first = next((i for i, e in enumerate(entries) if runs_script(e)), len(entries))
    updated.insert(min(first, len(updated)), entry)
    if updated == entries:
        return False
    settings["hooks"][event] = updated
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    settings_path.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return True


def install_claude_shell_guard(
    *, settings_path: Path = HOME / ".claude" / "settings.json",
    repo_root: Path = REPO_ROOT,
) -> bool:
    """Register the Windows shell guard without changing other Claude settings."""
    return _install_claude_hook(
        settings_path, "PreToolUse", "Bash|PowerShell", repo_root / "hooks" / "shell-syntax-guard.py"
    )


def install_claude_unslop_context(
    *, settings_path: Path = HOME / ".claude" / "settings.json",
    repo_root: Path = REPO_ROOT,
) -> bool:
    """Preload the unslop skill at Claude session start, since Claude rarely calls it unprompted."""
    return _install_claude_hook(
        settings_path, "SessionStart", "startup|clear|compact", repo_root / "hooks" / "unslop-context.py"
    )


def install_plugin_hooks() -> int:
    """Enable the local hook plugin for Codex and register Claude Code's settings hooks."""
    installed = 0
    try:
        if install_codex_plugin_config():
            installed += 1
        print(f"  {_green(f'Codex plugin enabled: {PLUGIN_ID}')}")
    except Exception as e:
        print(f"  {_red(f'FAILED: Codex plugin config — {e}')}")
    if platform.system() == "Windows":
        if install_claude_shell_guard():
            installed += 1
        print(f"  {_green('Claude Code shell syntax guard enabled')}")
    try:
        if install_claude_unslop_context():
            installed += 1
        print(f"  {_green('Claude Code unslop preload enabled')}")
    except Exception as e:
        print(f"  {_red(f'FAILED: Claude unslop preload — {e}')}")
    return installed


def install_skills(
    skills: list[str],
    *,
    skills_dir: Path = SKILLS_DIR,
    target_roots: list[Path] = TARGET_ROOTS,
    copy_target_roots: list[Path] = COPY_TARGET_ROOTS,
) -> int:
    """Install selected skills into each coding harness root and return success count."""
    installed = 0
    copy_roots = {_path_key(root) for root in copy_target_roots}
    for root in target_roots:
        root.mkdir(parents=True, exist_ok=True)
        copy_root = _path_key(root) in copy_roots
        for skill in skills:
            source = skills_dir / skill
            target = root / skill
            try:
                if copy_root:
                    make_copy(source, target)
                    relation = "<="
                else:
                    make_link(source, target)
                    relation = "->"
                installed += 1
                print(f"  {_green(f'{target} {relation} {source}')}")
            except Exception as e:
                print(f"  {_red(f'FAILED: {target} — {e}')}")
    return installed


# Called by setup.py and interactive_setup.py after install_skills; returns True when
# it wrote the file. Expands ~ to an absolute path, upgrades any legacy ~/.agents/skills
# entry in place, and leaves other entries and keys in skills.json as they are.
def install_antigravity_skills_config(
    config_path: Path = ANTIGRAVITY_SKILLS_CONFIG,
    entry_path: str | Path = ANTIGRAVITY_SKILLS_ENTRY,
) -> bool:
    """Register the copied skills root in Antigravity's global skills.json."""
    resolved_entry = str(Path(entry_path).expanduser())
    config = json.loads(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}
    entries = config.setdefault("entries", [])

    updated_entries = []
    has_entry = False
    changed = False
    for entry in entries:
        path_value = entry.get("path")
        if path_value == resolved_entry:
            if not has_entry:
                updated_entries.append(entry)
                has_entry = True
            else:
                changed = True
        elif path_value == LEGACY_ANTIGRAVITY_SKILLS_ENTRY:
            changed = True
            if not has_entry:
                updated_entries.append({**entry, "path": resolved_entry})
                has_entry = True
        else:
            updated_entries.append(entry)

    if not has_entry:
        updated_entries.append({"path": resolved_entry})
        changed = True

    if not changed:
        return False

    config["entries"] = updated_entries
    config_path.parent.mkdir(parents=True, exist_ok=True)
    config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    return True


def remove_retired_skills(
    retired_skills: list[str] | None = None,
    *,
    target_roots: list[Path] = TARGET_ROOTS,
) -> int:
    """Remove retired repo-managed skill directories from install targets."""
    retired_skills = RETIRED_SKILLS if retired_skills is None else retired_skills
    removed = 0

    for root in target_roots:
        root.mkdir(parents=True, exist_ok=True)
        for skill in retired_skills:
            target = root / skill
            try:
                if target.exists() or target.is_symlink() or _is_link_or_junction(target):
                    _remove_existing_target(target)
                    removed += 1
                    print(f"  {_yellow(f'Removed retired skill: {target}')}")
            except Exception as e:
                print(f"  {_red(f'FAILED: remove retired {target} — {e}')}")

    return removed


def remove_from_former_roots(
    skills: list[str],
    *,
    former_roots: list[Path] = FORMER_TARGET_ROOTS,
) -> int:
    """Remove repo-managed and retired skills from roots setup.py no longer installs into.

    Run after install_skills: the old ~/.agents/skills links point at the
    ~/.codex/skills copies this removes. Unrelated skills stay.
    """
    removed = 0
    for root in former_roots:
        for skill in [*skills, *RETIRED_SKILLS]:
            target = root / skill
            try:
                if target.exists() or target.is_symlink() or _is_link_or_junction(target):
                    _remove_existing_target(target)
                    removed += 1
                    print(f"  {_yellow(f'Removed from former root: {target}')}")
            except Exception as e:
                print(f"  {_red(f'FAILED: remove {target} — {e}')}")
    return removed


def install_global_instructions(
    links: list[tuple[Path, Path]] = GLOBAL_INSTRUCTION_LINKS,
    *,
    github_username: str | None = None,
) -> int:
    """Install repo-managed global instructions with local user identity."""
    installed = 0
    for source, target in links:
        try:
            if source.name == "AGENTS.md":
                identity = ""
                if github_username:
                    identity = (
                        "## User Identity\n\n"
                        f"- GitHub username: `{github_username}`.\n\n"
                    )
                target.parent.mkdir(parents=True, exist_ok=True)
                _remove_existing_target(target)
                target.write_text(
                    identity + source.read_text(encoding="utf-8").lstrip(),
                    encoding="utf-8",
                )
                relation = "<="
            else:
                make_file_link(source, target)
                relation = "->"
            installed += 1
            print(f"  {_green(f'{target} {relation} {source}')}")
        except Exception as e:
            print(f"  {_red(f'FAILED: {target} — {e}')}")
    return installed


def install_git_hooks(
    repo_root: Path = REPO_ROOT,
    hooks_dir_name: str = GIT_HOOKS_DIR_NAME,
) -> bool:
    """Point core.hooksPath at the repo-managed githooks directory."""
    hooks_dir = repo_root / hooks_dir_name
    if not (repo_root / ".git").exists() or not hooks_dir.is_dir():
        return False
    subprocess.run(
        ["git", "-C", str(repo_root), "config", "core.hooksPath", hooks_dir_name],
        check=True,
    )
    if platform.system() != "Windows":
        # Clones made without core.fileMode may lose the executable bit.
        for hook in hooks_dir.iterdir():
            if hook.is_file():
                hook.chmod(hook.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return True


# ── Main ─────────────────────────────────────────────────────────────────

def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description="Install sz-skills into coding harnesses.")
    parser.add_argument(
        "--github-username",
        help="GitHub username to add to the generated global agent instructions.",
    )
    args = parser.parse_args(argv)

    skills = discover_skills()

    if not skills:
        print(_red("No skills found."))
        sys.exit(1)

    print(_cyan(f"Installing skills for: {', '.join(skills)}"))

    remove_retired_skills()

    install_skills(skills)
    remove_from_former_roots(skills)
    try:
        if install_antigravity_skills_config():
            print(f"  {_green(f'{ANTIGRAVITY_SKILLS_CONFIG} += {ANTIGRAVITY_SKILLS_ENTRY}')}")
    except Exception as e:
        print(f"  {_red(f'FAILED: {ANTIGRAVITY_SKILLS_CONFIG} — {e}')}")

    print(f"\n{_cyan('Installing global instructions')}")
    github_username = resolve_github_username(args.github_username)
    if github_username is None:
        print(
            f"  {_yellow('GitHub username unresolved; installing global instructions without a user identity.')}"
        )
    install_global_instructions(github_username=github_username)

    print(f"\n{_cyan('Syncing Codex hook plugin files')}")
    try:
        if sync_codex_hook_plugin_hooks() == 0:
            print(f"  {_green('Already in sync')}")
    except Exception as e:
        print(f"  {_red(f'FAILED: Codex hook plugin sync — {e}')}")

    print(f"\n{_cyan('Enabling plugin hooks')}")
    install_plugin_hooks()

    print(f"\n{_cyan('Registering git hooks')}")
    try:
        if install_git_hooks():
            print(f"  {_green(f'core.hooksPath -> {GIT_HOOKS_DIR_NAME}')}")
        else:
            print(f"  {_yellow('Skipped: not a git repo or no githooks directory')}")
    except Exception as e:
        print(f"  {_red(f'FAILED: git hooks — {e}')}")

    print(f"\n{_cyan('Done. Skills, global instructions, and plugin hooks are installed.')}")


if __name__ == "__main__":
    main()
