# YoYo｜项目级工程治理 Skill

版本：**1.5.2**  
定位：**仅当前项目工作区生效，不做全局安装**  
受众：个人开发者及其 AI Agent

> 📖 **使用手册**：[YoYo V1.5.2 使用手册](YoYo_V1.5.2.md) — 安装步骤、六种工作流用法与常见问题，看这一份即可上手。

## 这是什么

YoYo 是当前项目唯一的工程治理 Skill 入口，内部包含六种工作流：新建、接管、二次开发、重构、维护、迁移。它不把六种模式拆成六个独立 Skill，也不把一个项目的技术规则扩散到其他项目。

## 安装

按 Agent 平台选择 `install/` 中的说明（安装时可二选一：**按需加载**仅装 Skill，或**常驻规则**额外写入根目录短指针防被全局规则跳过）：
- Antigravity：`.agents/skills/yoyo/` + 可选根目录 `AGENTS.md`（见 `install/ANTIGRAVITY.md`）
- Claude Code：`.claude/skills/yoyo/` + 可选根目录 `CLAUDE.md`（见 `install/CLAUDE_CODE.md`）
- Codex：`.agents/skills/yoyo/` + 可选根目录 `AGENTS.md`（见 `install/CODEX.md`）
- 其他平台：必须先确认官方支持的项目级发现目录；不猜路径（见 `install/OTHER_AGENTS.md`）。
- 本地一键安装（可选）：运行 `python scripts/install.py`（支持交互式选择平台与激活模式，也支持 `--target / --platform / --mode / --local-only / --dry-run`）。

**禁止全局安装**：不放入 `~/.claude/skills/`、`~/.agents/skills/` 或系统级目录。

项目级安装限定 Skill 的适用/发现范围，不等于安全沙箱；实际文件、命令和网络权限仍由平台 sandbox/permission 控制。

## 项目状态

项目专属状态放在项目根目录 `.yoyo/`，与 Skill 本体分离。Skill 升级不得覆盖 `.yoyo/`。新项目按需从 `templates/project-state/` 创建；旧项目先读取已有资料，不强迫迁移目录或重建项目。

## 每次任务基本流程

1. 识别当前项目根目录，读取 `.yoyo/` 中已有项目档案（若存在）。
2. 选择一个主工作流；确有必要时组合次工作流。
3. 按 `core/specification-dispatch.md` 路由索引按需读取适用规范章节，不全量加载。
4. 按风险分级（R0–R3）决定走 Fast Path 还是建立工作单与用户确认。
5. 交付时提供真实执行证据（E0–E5）、未验证项和恢复方法。

## 六种工作流

| 目标 | 模式 | 入口文件 |
|---|---|---|
| 从零建设 | NEW_PROJECT | `workflows/new-project.md` |
| 接手并理解旧项目 | PROJECT_TAKEOVER | `workflows/project-takeover.md` |
| 增加功能/改变行为 | SECONDARY_DEVELOPMENT | `workflows/secondary-development.md` |
| 保持行为、改善结构 | REFACTORING | `workflows/refactoring.md` |
| 修复缺陷/稳定性 | MAINTENANCE | `workflows/maintenance.md` |
| 更换技术/平台/数据 | MIGRATION | `workflows/migration.md` |

工作流可以串联，但要拆清阶段和验收目标，例如 TAKEOVER → REFACTORING → SECONDARY_DEVELOPMENT。

## 规范架构

- `SKILL.md`：唯一入口和核心规则。
- `core/`：工作区边界、路由、规范调度（含章节路由、体积约束与 UI 覆盖条款）和质量门禁。
- `workflows/`：六种任务流程。
- `assessment/`：接管评估方法（盘点、架构、代码质量、安全、技术债）。
- `checklists/`：初始化、开发、重构、测试与发布检查清单。
- `install/`：平台项目级安装说明。
- `references/`：选定的原始规范，按需读取。
- `templates/project-state/`：复制到项目 `.yoyo/` 的档案模板。
- `templates/`：任务、评估、风险和交付模板。
- `scripts/install.py`：无依赖可选本地安装脚本（交互式选择平台与按需/常驻激活模式）。
- `scripts/validate.py`：无依赖静态自检脚本（支持 `--pack` 打包发布包）。

## 关键提醒与使用示例

- 不做全局安装；项目级 Skill 不等于操作系统安全沙箱；旧项目不强制重建或伪造历史记录；未执行的测试不得标为通过；发现规范冲突时列明条款并暂停冲突部分，不静默选边。
- “按 YoYo 新建流程初始化当前工作区，先确定骨架，再做最小可运行基线。”
- “按 YoYo 接管流程只读评估当前仓库，不改业务代码。”
- “按 YoYo 二开流程增加这个功能，先给影响分析和验收计划。”
- “按 YoYo 重构流程改善这个模块，保持外部行为不变。”
- “按 YoYo 维护流程修复这个 Bug，先复现和定位根因。”
- “按 YoYo 迁移流程制定分阶段方案，先给备份、校验、切换和回滚计划。”

## 升级原则

升级 Skill 本体与迁移项目档案是两件事。更新 Skill 时先比较文件差异；`.yoyo/` 中的项目规则、决策、例外和历史报告不由 Skill 包覆盖。可通过 `python scripts/validate.py` 验证包结构与链接完整性。
