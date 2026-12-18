# Antigravity｜当前工作区安装

Antigravity 支持项目级 Skill 发现与根目录常驻规则。将整个 `yoyo` Skill 文件夹放到：

```text
<项目根目录>/.agents/skills/yoyo/SKILL.md
```

**禁止全局安装**：不要放到 `~/.gemini/antigravity/skills/`、`~/.agents/skills/` 或系统级目录。

## 激活模式选择（安装时必问）

1. **按需加载（`on-demand`）**：仅放置 `.agents/skills/yoyo/`，不修改仓库根目录。适合偶尔按需触发或不希望在开源/多人仓根目录新增规则文件的场景。
2. **常驻规则（`always-on`，推荐个人主力项目）**：Antigravity 对 Skill 采用按需加载，若全局已启常驻规则（如 `ponytail`），可能默认跳过 YoYo。在仓库根目录 `AGENTS.md` 写入/追加短指针（不复制全文、不覆盖已有内容），并初始化 `.yoyo/AGENT_RULES.md`：

```markdown
<!-- yoyo:start -->
## YoYo 工程治理入口

1. **任务前必读**：执行任何修改仓库文件，或进行方案设计、架构/代码/安全评估前，先读取并遵循 `.agents/skills/yoyo/SKILL.md` 与 `.yoyo/AGENT_RULES.md`，按需查阅 `.yoyo/` 已有项目档案。
2. **纯问答例外**：仅概念/说明类问答且不改动仓库时，无需走完整流程。
3. **冲突裁决**：与全局规则冲突时，流程阶段、风险门禁、五条底线与验收证据优先服从 YoYo。
<!-- yoyo:end -->
```

若根目录已有 `AGENTS.md`，仅追加上述区块；若项目为开源仓，可按需将新增路径写入 `.git/info/exclude` 仅本地生效。也可运行 `scripts/install.py` 完成交互式或命令行安装。
