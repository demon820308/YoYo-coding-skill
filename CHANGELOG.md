# Changelog

## 1.5.2 (2026-12-18)

- 新增安装/首次初始化时的激活模式二选一机制（`on-demand` 按需加载 vs `always-on` 常驻根目录短指针），解决在已配置全局常驻规则（如 `ponytail`）的环境下 YoYo Skill 易被跳过的问题（更新 `SKILL.md §8`、`core/workspace-scope.md`、`install/CODEX.md`、`install/CLAUDE_CODE.md`）。
- 新增 Antigravity 项目级安装说明 `install/ANTIGRAVITY.md`（同步登记至 `manifest.json`、`README.md` 与 `PACKAGE_MANIFEST.txt`）。
- 新增零依赖可选本地安装脚本 `scripts/install.py`，支持交互式及命令行安装、防全局安装护栏、已有 `AGENTS.md`/`CLAUDE.md` 幂等追加、保留已有 `.yoyo/AGENT_RULES.md`（并避免 `.yoyo/PROJECT_RULES.md` 死链）以及可选 `.git/info/exclude` 仅本地生效模式。

## 1.5.1 (2026-12-11)

- 消除孤岛文件：在 `SKILL.md` 与六个 `workflows/*.md` 中显式挂载 `assessment/*`、`checklists/*`、`core/quality-gates.md`、`templates/project-state/` 及输出模板。
- 修复交叉引用断链：`checklists/development.md` 与 `checklists/refactoring.md` 的旧章节引用修正为 `SKILL.md §3`；`references/README.md` 修正为“以上五份”并补充《项目实施与持续验收规范》外部来源文件名映射。
- `core/specification-dispatch.md` 新增 5 份规范的高频场景章节/行段路由索引、700/1200 行文件与 100/300 行函数柔性体积约束（同步加入 `checklists/development.md`、`checklists/refactoring.md`），以及 UI 规范方案 A 适配覆盖条款（保持 `references/UI 设计质量与反模板化规范.md` 原文不变，例外映射至 `.yoyo/EXCEPTIONS.md`）。
- 优化运行效率与触发：`SKILL.md` 补充轻任务快速通道（Fast Path）边界、优化 frontmatter `description` 触发词，并将 `core/workspace-scope.md` 移出常规任务每次必读路径。
- 修补 `templates/project-state/PROJECT_PROFILE.yaml` Schema（`lifecycle_stage` 补 `new`、统一 `"unknown"` 引号、补充 `specifications` 示例）。
- 移除开发过程文档 `DESIGN_REVIEW.md` 与重复说明 `USAGE.md`（核心用法并入 `README.md`），新增零依赖静态自检与打包脚本 `scripts/validate.py`。

## 1.5.0

- 明确 YoYo 仅为当前项目工作区级 Skill，禁止全局安装。
- 增加 Claude Code 与 Codex 项目级安装适配说明；其他平台要求核对官方目录，不猜测。
- 明确 Skill 本体与 `.yoyo/` 项目治理档案分离，升级不得覆盖项目状态。
- 明确项目生命周期状态与本次任务模式是两个维度。
- 六种工作流补齐入口、步骤、退出条件和组合/切换规则。
- 规范参考集收敛为通用工程、持续验收、项目启动、桌面三端、UI 五份原文；旧版重叠资料不再并列作为运行时权威。
- `PROJECT_PROFILE.yaml` 未知风险默认 `unknown`，不再默认 R1。
- 明确工作区级安装不等于安全沙箱。
