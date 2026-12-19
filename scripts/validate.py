#!/usr/bin/env python3
"""Static integrity validator and optional ZIP packager for YoYo Skill."""

from __future__ import annotations

import argparse
from collections import deque
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
META_EXEMPT = {
    "CHANGELOG.md",
    "PACKAGE_MANIFEST.txt",
    "README.md",
    "SKILL.md",
    "VERSION",
    "manifest.json",
    "references/README.md",
    "scripts/validate.py",
}
VERBATIM_SPECS = {
    "references/UI 设计质量与反模板化规范.md",
    "references/三端规范-通用复用版-V1.1-修订稿.md",
    "references/软件工程规范-通用复用版-增强版.md",
    "references/项目启动规范.md",
    "references/项目实施与持续验收规范-通用复用版-V1.0.md",
}
KNOWN_DIRS = ("assessment", "checklists", "core", "install", "references", "scripts", "templates", "workflows")
PATH_RE = re.compile(r"`((?:\.\./)?(?:assessment|checklists|core|install|references|scripts|templates|workflows)/[^`\r\n]+)`")
SEC_RE = re.compile(r"SKILL\.md\s*§(\d+(?:\.\d+)?)")


def list_actual_files() -> set[str]:
    files = set()
    for p in ROOT.rglob("*"):
        if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts and p.suffix != ".pyc":
            files.add(p.relative_to(ROOT).as_posix())
    return files


def is_glob_or_placeholder(raw: str) -> bool:
    return any(ch in raw for ch in ("*", "<", ">"))


def resolve_ref(src: Path, raw: str) -> Path | None:
    if is_glob_or_placeholder(raw):
        return None
    for base in (src.parent, ROOT):
        cand = (base / raw.rstrip("/")).resolve()
        try:
            cand.relative_to(ROOT)
        except ValueError:
            continue
        if cand.exists():
            return cand
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate YoYo Skill package integrity.")
    parser.add_argument("--pack", help="Optional output ZIP path when all checks pass.")
    args = parser.parse_args()

    errors: list[str] = []
    actual = list_actual_files()

    # 1. Manifest & version consistency
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("version") != version:
        errors.append(f"VERSION ({version}) != manifest.json version ({manifest.get('version')})")
    for rel in [manifest.get("entrypoint", ""), manifest.get("specification_dispatch", ""), *manifest.get("references", [])]:
        if rel not in actual:
            errors.append(f"manifest.json points to missing file: {rel}")

    pkg_lines = [ln.strip() for ln in (ROOT / "PACKAGE_MANIFEST.txt").read_text(encoding="utf-8").splitlines() if ln.strip()]
    pkg_set = set(pkg_lines)
    if len(pkg_lines) != len(pkg_set):
        errors.append("PACKAGE_MANIFEST.txt contains duplicate entries")
    for missing in sorted(pkg_set - actual):
        errors.append(f"Listed in PACKAGE_MANIFEST.txt but missing on disk: {missing}")
    for extra in sorted(actual - pkg_set):
        errors.append(f"Present on disk but missing from PACKAGE_MANIFEST.txt: {extra}")

    # 2. SKILL.md line budget, headings & YAML checks
    skill_lines = (ROOT / "SKILL.md").read_text(encoding="utf-8").splitlines()
    if len(skill_lines) > 200:
        errors.append(f"SKILL.md exceeds 200 lines ({len(skill_lines)})")
    skill_secs = {m.group(1) for ln in skill_lines if (m := re.match(r"^##\s+(\d+)\.", ln))}

    profile_text = (ROOT / "templates/project-state/PROJECT_PROFILE.yaml").read_text(encoding="utf-8")
    if "new | prototype" not in profile_text:
        errors.append("PROJECT_PROFILE.yaml lifecycle_stage comment missing 'new'")
    if re.search(r":\s+unknown\s*(?:#.*)?$", profile_text, re.MULTILINE):
        errors.append("PROJECT_PROFILE.yaml contains unquoted unknown")
    if "示例:" not in profile_text:
        errors.append("PROJECT_PROFILE.yaml missing specifications example comment")

    ref_readme = (ROOT / "references/README.md").read_text(encoding="utf-8")
    if "前四份" in ref_readme:
        errors.append("references/README.md still says '前四份'")

    # 3. Link validation & reachability BFS from SKILL.md
    reachable: set[str] = {"SKILL.md"}
    queue: deque[str] = deque(["SKILL.md"])
    md_files = sorted(f for f in actual if f.endswith(".md") and f not in VERBATIM_SPECS)

    for rel in md_files:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for sec in SEC_RE.findall(text):
            if sec not in skill_secs:
                errors.append(f"{rel}: broken section reference SKILL.md §{sec}")
        if rel == "SKILL.md":
            for sec in re.findall(r"(?<!\S)§(\d+(?:\.\d+)?)", text):
                if sec not in skill_secs:
                    errors.append(f"SKILL.md: broken self section reference §{sec}")
        for ref in PATH_RE.findall(text):
            if is_glob_or_placeholder(ref):
                continue
            if ref.endswith("/"):
                dir_key = ref.rstrip("/").lstrip("./")
                if not any(f.startswith(dir_key + "/") for f in actual) and not (ROOT / dir_key).is_dir():
                    errors.append(f"{rel}: missing directory reference {ref}")
            elif resolve_ref(ROOT / rel, ref) is None:
                errors.append(f"{rel}: broken path reference {ref}")

    while queue:
        cur = queue.popleft()
        if not cur.endswith(".md") or cur in VERBATIM_SPECS:
            continue
        text = (ROOT / cur).read_text(encoding="utf-8")
        for ref in PATH_RE.findall(text):
            if ref.endswith("/"):
                if ref == "templates/project-state/":
                    for child in sorted(f for f in actual if f.startswith("templates/project-state/")):
                        if child not in reachable:
                            reachable.add(child)
                            queue.append(child)
                continue
            target = resolve_ref(ROOT / cur, ref)
            if target is not None and target.is_file():
                t_rel = target.relative_to(ROOT).as_posix()
                if t_rel not in reachable:
                    reachable.add(t_rel)
                    queue.append(t_rel)

    orphans = sorted((actual - META_EXEMPT) - reachable)
    for orph in orphans:
        errors.append(f"Orphan file unreachable from SKILL.md: {orph}")

    if errors:
        for err in errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"[PASS] version={version}, files={len(actual)}, reachable={len(reachable)}, orphans=0, broken_links=0")

    if args.pack:
        out = Path(args.pack).resolve()
        with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for rel in sorted(actual):
                zf.write(ROOT / rel, arcname=f"yoyo/{rel}")
        with zipfile.ZipFile(out, "r") as zf:
            bad = zf.testzip()
            if bad is not None:
                print(f"[FAIL] ZIP corruption at {bad}", file=sys.stderr)
                return 1
            print(f"[PACK] {out} ({len(zf.namelist())} entries, testzip=OK)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
