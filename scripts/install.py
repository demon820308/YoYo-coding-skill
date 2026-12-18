#!/usr/bin/env python3
"""Optional local project-workspace installer for YoYo Skill (stdlib only)."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent.parent

PLATFORMS: dict[str, dict[str, str]] = {
    "antigravity": {
        "label": "Antigravity",
        "skill_rel": ".agents/skills/yoyo",
        "pointer_file": "AGENTS.md",
    },
    "codex": {
        "label": "Codex",
        "skill_rel": ".agents/skills/yoyo",
        "pointer_file": "AGENTS.md",
    },
    "claude-code": {
        "label": "Claude Code",
        "skill_rel": ".claude/skills/yoyo",
        "pointer_file": "CLAUDE.md",
    },
}

POINTER_START = "<!-- yoyo:start -->"
POINTER_END = "<!-- yoyo:end -->"


def build_pointer_block(skill_rel: str) -> str:
    skill_entry = f"{skill_rel}/SKILL.md"
    return (
        f"{POINTER_START}\n"
        "## YoYo 工程治理入口\n\n"
        f"1. **任务前必读**：执行任何修改仓库文件，或进行方案设计、架构/代码/安全评估前，先读取并遵循 `{skill_entry}` 与 `.yoyo/AGENT_RULES.md`，并按需查阅 `.yoyo/` 中已有项目档案。\n"
        "2. **纯问答例外**：仅回答概念/说明类问题且不改动仓库时，无需走完整任务流程。\n"
        "3. **冲突裁决**：与全局规则冲突时，流程阶段、风险门禁、五条底线与验收证据优先服从 YoYo。\n"
        f"{POINTER_END}\n"
    )


def is_under(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def check_target_safety(target: Path, skill_dir: Path) -> str | None:
    resolved_target = target.resolve()
    resolved_skill = skill_dir.resolve()
    home = Path.home().resolve()

    if resolved_target == ROOT or is_under(resolved_target, ROOT):
        return f"Refusing to install YoYo inside its own source directory: {ROOT}"

    if resolved_target == Path(resolved_target.anchor):
        return f"Refusing to install into filesystem root: {resolved_target}"

    forbidden_targets = {
        home,
        home / ".claude",
        home / ".agents",
        home / ".gemini",
        home / ".codex",
    }
    if resolved_target in forbidden_targets:
        return f"Global/user-level installation is forbidden: {resolved_target}"

    forbidden_skill_parents = (
        home / ".claude" / "skills",
        home / ".agents" / "skills",
        home / ".gemini",
        home / ".codex",
    )
    for parent in forbidden_skill_parents:
        if is_under(resolved_skill, parent):
            return f"Global/user-level skill directory is forbidden: {resolved_skill}"

    for sys_root in (Path("/etc"), Path("/usr"), Path("/opt"), Path("C:/Windows")):
        if sys_root.exists() and is_under(resolved_target, sys_root.resolve()):
            return f"System directory installation is forbidden: {resolved_target}"

    return None


def prompt_choice(prompt: str, options: list[tuple[str, str]], default_idx: int = 0) -> str:
    if not sys.stdin.isatty():
        raise SystemExit(f"[FAIL] Missing required argument in non-interactive mode: {prompt}")
    print(f"\n{prompt}")
    for i, (_, desc) in enumerate(options, start=1):
        mark = " (默认)" if i - 1 == default_idx else ""
        print(f"  {i}. {desc}{mark}")
    while True:
        raw = input(f"请选择 [1-{len(options)}] (回车默认 {default_idx + 1}): ").strip()
        if not raw:
            return options[default_idx][0]
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1][0]
        print("输入无效，请重新选择。")


def prompt_yes_no(prompt: str, default: bool = False) -> bool:
    if not sys.stdin.isatty():
        return default
    hint = "Y/n" if default else "y/N"
    raw = input(f"{prompt} [{hint}]: ").strip().lower()
    if not raw:
        return default
    return raw in ("y", "yes")


def load_manifest_files() -> list[str]:
    manifest_path = ROOT / "PACKAGE_MANIFEST.txt"
    return [ln.strip() for ln in manifest_path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def prepare_agent_rules(target: Path) -> str:
    template = (ROOT / "templates/project-state/AGENT_RULES.md").read_text(encoding="utf-8")
    if not (target / ".yoyo/PROJECT_RULES.md").exists():
        template = template.replace(
            "和 `.yoyo/PROJECT_RULES.md`",
            "与 `.yoyo/` 中已有项目档案（如 `.yoyo/PROJECT_PROFILE.yaml`、`.yoyo/ARCHITECTURE.md`）",
        )
    return template


def update_git_exclude(target: Path, entries: list[str], dry_run: bool) -> bool:
    exclude_path = target / ".git" / "info" / "exclude"
    if not exclude_path.is_file():
        return False
    existing = exclude_path.read_text(encoding="utf-8")
    existing_lines = {ln.strip() for ln in existing.splitlines()}
    to_add = [e for e in entries if e not in existing_lines]
    if not to_add:
        return True
    if not dry_run:
        sep = "" if (not existing or existing.endswith("\n")) else "\n"
        block = sep + "# YoYo local-only files\n" + "\n".join(to_add) + "\n"
        exclude_path.write_text(existing + block, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install YoYo Skill into a project workspace (on-demand or always-on root pointer)."
    )
    parser.add_argument("--target", help="Target project workspace root directory.")
    parser.add_argument("--platform", choices=sorted(PLATFORMS), help="Target Agent platform.")
    parser.add_argument(
        "--mode",
        choices=("on-demand", "always-on"),
        help="Activation mode: on-demand (skill only) or always-on (skill + root pointer + .yoyo/AGENT_RULES.md).",
    )
    parser.add_argument(
        "--local-only",
        action="store_true",
        help="Add installed paths to target .git/info/exclude so they stay untracked locally.",
    )
    parser.add_argument("--force", action="store_true", help="Overwrite an existing YoYo skill directory.")
    parser.add_argument("--dry-run", action="store_true", help="Preview planned actions without writing files.")
    args = parser.parse_args()

    # 1. Target workspace
    target_raw = args.target
    if not target_raw:
        if not sys.stdin.isatty():
            print("[FAIL] --target is required in non-interactive mode.", file=sys.stderr)
            return 1
        target_raw = input("请输入目标项目根目录路径: ").strip()
    target = Path(target_raw).expanduser()
    if not target.is_dir():
        print(f"[FAIL] Target directory does not exist: {target}", file=sys.stderr)
        return 1
    target = target.resolve()

    # 2. Platform
    platform_key = args.platform or prompt_choice(
        "选择目标 Agent 平台：",
        [
            ("antigravity", "Antigravity (.agents/skills/yoyo + 根目录 AGENTS.md)"),
            ("codex", "Codex (.agents/skills/yoyo + 根目录 AGENTS.md)"),
            ("claude-code", "Claude Code (.claude/skills/yoyo + 根目录 CLAUDE.md)"),
        ],
        default_idx=0,
    )
    platform = PLATFORMS[platform_key]
    skill_rel = platform["skill_rel"]
    skill_dir = target / skill_rel

    # 3. Safety check (forbid global install)
    safety_err = check_target_safety(target, skill_dir)
    if safety_err:
        print(f"[FAIL] {safety_err}", file=sys.stderr)
        return 1

    # 4. Activation mode
    mode = args.mode or prompt_choice(
        "选择 YoYo 激活模式：",
        [
            ("on-demand", "按需加载：仅安装 Skill 目录，不改动仓库根目录"),
            (
                "always-on",
                f"常驻规则：安装 Skill + 根目录 {platform['pointer_file']} 短指针 + .yoyo/AGENT_RULES.md（防全局规则跳过）",
            ),
        ],
        default_idx=1,
    )

    # 5. Optional local-only git exclude
    local_only = args.local_only
    if not local_only and args.mode is None and (target / ".git" / "info" / "exclude").is_file():
        local_only = prompt_yes_no("是否将安装文件写入 .git/info/exclude（仅本地生效、不提交 Git）？", default=False)

    # 6. Existing skill check
    if skill_dir.exists() and not args.force:
        print(
            f"[FAIL] Target skill directory already exists: {skill_dir}\n"
            "       Compare/backup first, or rerun with --force to overwrite the skill directory (.yoyo/ is never overwritten).",
            file=sys.stderr,
        )
        return 1

    manifest_files = load_manifest_files()
    prefix = "[DRY-RUN] " if args.dry_run else ""

    # 7. Copy Skill files from PACKAGE_MANIFEST.txt
    if not args.dry_run:
        if skill_dir.exists():
            shutil.rmtree(skill_dir)
        for rel in manifest_files:
            src = ROOT / rel
            dst = skill_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    print(f"{prefix}[SKILL] {skill_dir} ({len(manifest_files)} files, platform={platform['label']})")

    exclude_entries = [f"{skill_rel}/"]

    # 8. Always-on root pointer + .yoyo/AGENT_RULES.md
    if mode == "always-on":
        pointer_name = platform["pointer_file"]
        pointer_path = target / pointer_name
        pointer_block = build_pointer_block(skill_rel)
        exclude_entries.append(pointer_name)

        if pointer_path.exists():
            existing_text = pointer_path.read_text(encoding="utf-8")
            if POINTER_START in existing_text or ".yoyo/AGENT_RULES.md" in existing_text:
                print(f"{prefix}[SKIP] {pointer_path} already references YoYo")
            else:
                if not args.dry_run:
                    sep = "\n\n" if existing_text and not existing_text.endswith("\n\n") else ""
                    if existing_text.endswith("\n") and not existing_text.endswith("\n\n"):
                        sep = "\n"
                    pointer_path.write_text(existing_text + sep + pointer_block, encoding="utf-8")
                print(f"{prefix}[APPEND] {pointer_path} (short pointer appended, existing content preserved)")
        else:
            if not args.dry_run:
                pointer_path.write_text(f"# {target.name} — Agent 入口规则\n\n{pointer_block}", encoding="utf-8")
            print(f"{prefix}[CREATE] {pointer_path} (root short pointer)")

        agent_rules_path = target / ".yoyo" / "AGENT_RULES.md"
        exclude_entries.append(".yoyo/AGENT_RULES.md")
        if agent_rules_path.exists():
            print(f"{prefix}[KEEP] {agent_rules_path} already exists (preserved)")
        else:
            if not args.dry_run:
                agent_rules_path.parent.mkdir(parents=True, exist_ok=True)
                agent_rules_path.write_text(prepare_agent_rules(target), encoding="utf-8")
            print(f"{prefix}[CREATE] {agent_rules_path} (project agent rules source of truth)")

    # 9. Optional .git/info/exclude
    if local_only:
        if update_git_exclude(target, exclude_entries, args.dry_run):
            print(f"{prefix}[GIT-EXCLUDE] Updated {target / '.git/info/exclude'}")
        else:
            print(f"{prefix}[WARN] --local-only requested but {target / '.git/info/exclude'} not found")

    print(f"{prefix}[DONE] YoYo installed in {mode} mode.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
