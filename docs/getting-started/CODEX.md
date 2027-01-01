# 在 Codex 中使用 CCFA Skills

[返回主页](../../README.md) · [Claude Code](CLAUDE_CODE.md) · [Cursor](CURSOR.md) · [Gemini CLI](GEMINI_CLI.md) · [其他 Agent](OTHER_AGENTS.md)

## 前置条件

- 推荐轻量 release 安装只需 Python 3.10+。
- 下方完整源码方案需要 Git；使用 `npx skills` 还需 Node.js 22.20.0 或更高版本（本地核验 `skills` CLI 1.5.22 的要求；其他版本以安装器的 `engines` 声明为准）。
- Codex 会自动检测 skill 变化；如果更新未显示，再重启 Codex。官方加载规则见 [Build skills](https://learn.chatgpt.com/docs/build-skills)。

## 推荐安装

下载并解压 [0.27.0 的 lean 包](https://github.com/mikubaka88/CCFA-Skills/releases/tag/v0.27.0)，按[安装矩阵](../INSTALLATION_MATRIX.zh-CN.md#轻量-release-安装推荐)核验 SHA-256。将 `<lean-dir>` 换成解压后的 `ccfa-skills-0.27.0-lean` 目录，将 `<skills-root>` 换成 Codex 实际技能根目录（全局安装通常为 `$CODEX_HOME/skills`，未设置时为 `~/.codex/skills`）：

```text
python -B "<lean-dir>/tools/install_release.py" --source "<lean-dir>" --target "<skills-root>" --dry-run
python -B "<lean-dir>/tools/install_release.py" --source "<lean-dir>" --target "<skills-root>"
```

这条路线保留 18 个技能、相邻模板、真实原文 Markdown 与绘图素材，完整范例 PDF 按需显式安装。更新保护个人改动和偏好，并清理所选范围内未改动的受管退役文件；见[更新说明](AUTO_UPDATE.md)。

## Codex 插件市场

安装以下任一方案都能在 Codex 中使用 18 个技能。请只启用一种来源。若同时启用插件和散装技能，同一默认提示可能加载两份指令。迁移前请先确认已有技能的位置和个人改动，再停用重复入口。

### 用自然语言选择技能

插件自带本地只读 MCP 服务 `ccfa-research`。直接从 GitHub 安装时，Codex 需要能从 PATH 运行 `python3`（建议 3.10+）。Windows 上如果 `python3` 打开应用商店，而 `python --version` 显示可用版本，使用下方的轻量本地市场。启用插件后打开新会话即可使用，无需改写全局或项目的 `AGENTS.md`，也无需安装 Python 包或启用 hooks。只需使用原有散装安装方式时，可以跳过这个服务。

Codex 可能只展示技能名称和路径。插件在 MCP 工具说明中提供简短的选择规则，覆盖计算机科研任务，包括摘要起草和单句润色。模型应先读取 `ccf-humanization` 和 `ccf-common` 的 `SKILL.md`，再查阅 [路由表](../../ccf-common/references/routing.md)，最后读取相应专项技能。已经加载过的预检可以复用。

[服务脚本](../../tools/codex_preflight.py)通过标准输入和输出与 Codex 通信，只提供无参数工具 `read_preflight`，按顺序返回插件里的两份公共规则。它不需要论文内容或用户提示，不扫描工作区，不联网，也不写入文件。模型也可以直接读取相同的文件。

### 直接从 GitHub 安装

使用支持 `codex plugin` 的 Codex CLI 和 Git。远程市场跟踪仓库默认分支，会下载完整仓库（含范例 PDF）。

```bash
codex plugin marketplace add mikubaka88/CCFA-Skills
codex plugin add ccfa-skills@ccfa
codex plugin list --marketplace ccfa
```

后续运行 `codex plugin marketplace upgrade ccfa`。如果网络较慢或刷新时克隆超时，可用下方轻量方案。

### 轻量本地市场

此方案需要 Python 3.10+。Git 只检出所需文件，跳过写作范例 PDF，保留原文 Markdown、模板和绘图素材。已有完整 Git 副本时，可直接从仓库根目录执行导出命令。

```bash
git clone --filter=blob:none --sparse --depth=1 https://github.com/mikubaka88/CCFA-Skills.git
cd CCFA-Skills
git sparse-checkout set --no-cone '/*' '!/ccf-paper-writer/**/*.pdf'
python -B tools/export_codex_marketplace.py
```

Windows 本地导出会核对 `python.exe` 是否指向当前解释器。匹配时，生成的插件用 `python` 启动服务，保留隔离参数，文件中不写入个人安装路径。其他环境沿用 `python3`。导出读取当前 Git 提交，不包含未提交的改动。

导出成功后，若已添加同名远程市场，先运行 `codex plugin marketplace remove ccfa` 再切换来源。请保留本地仓库和导出目录。

```bash
codex plugin marketplace add ./ccfa-workfiles/codex-marketplace
codex plugin add ccfa-skills@ccfa
```

更新时在仓库根目录依次执行以下命令。某一步失败时先处理错误，再继续。

```bash
git pull --ff-only
python -B tools/export_codex_marketplace.py
codex plugin add ccfa-skills@ccfa
```

Codex 会复制整个插件源目录，包括 Git 忽略的文件。请将本地市场指向导出目录，避免把含凭据或私人材料的工作区注册为市场。导出器从 `HEAD` 读取公开文件，排除 Git 元数据、未提交的修改和个人配置。请勿在导出目录中编辑或存放文件。发现额外文件或个人修改时，导出器会停止。

### 验证调用

安装或更新后，在不同的新会话中尝试以下请求，观察 Codex 的工具记录。

- “把机器学习论文摘要里的这两句压缩成一句英文，保留数字。We evaluate on one dataset. Accuracy rises from 81% to 82%.” 应加载 `ccf-paper-writer`。
- “帮我设计消融实验，区分检索分块和重排序带来的收益。” 应加载 `ccf-experiment-designer`。
- “换模型了，先看上次的观察，想想还有什么解释，暂时不跑。” 应由 `ccf-pipeline-orchestrator` 接续研究，保留实测结果，独立考虑新解释。
- “把周五三点开会的通知改得口语一点。” 应跳过 CCF。

自然语言选择取决于模型和客户端。若没有触发，运行 `python3 --version`（Windows 本地导出选用 `python` 时改为 `python --version`）、`codex mcp list` 和 `codex plugin list --marketplace ccfa`，确认解释器、`ccfa-research` 和插件可用。若客户端不显示 MCP 说明、策略禁用本地服务，或需明确指定某个技能，可以输入 `$` 搜索技能，或在插件模式下直接输入以下请求。

```text
使用 $ccfa-skills:ccf-paper-reviewer 检查这篇稿子的实验能否支撑结论，只列问题，不改写。
```

lean、手动复制或 npx 安装时使用 `$ccf-paper-reviewer`。默认提示同时列出两种名称，由 Codex 匹配当前安装的技能。插件和散装技能的单独调用名不能互换。

[市场清单](../../.agents/plugins/marketplace.json)指向仓库根目录，[插件清单](../../.codex-plugin/plugin.json)逐项列出技能目录。发布插件时请同步维护这些路径，参见 [Build plugins](https://learn.chatgpt.com/docs/build-plugins)。

## Git 与 npx 完整源码方案

这条路线仍下载仓库中的完整 PDF；需要完整离线源码或自行维护时使用。

先查看仓库中可安装的 skills：

```powershell
npx skills add mikubaka88/CCFA-Skills --list
```

将全部 18 个 skills 安装到 Codex：

```powershell
npx skills add mikubaka88/CCFA-Skills --global --agent codex --skill '*' --yes --copy
```

这条命令仅复制 skill 目录；使用 LaTeX 模板或部分安装时，请从同一版本的仓库[补齐相邻资源](../INSTALLATION_MATRIX.zh-CN.md#sibling-resources)。

只安装部分 skills 时必须包含两个前置模块：`ccf-humanization` 和 `ccf-common`。例如：

```powershell
npx skills add mikubaka88/CCFA-Skills --global --agent codex --skill ccf-common --skill ccf-humanization --skill ccf-paper-writer --skill ccf-visual-composer --yes --copy
```

验证：

```powershell
npx skills list --global --agent codex
```

确认列表中已显示所需 skills 后，直接描述任务：

```text
使用 CCFA Skills 检索这个方向的公开 benchmark，并设计主实验与消融；不要虚构结果。
```

## npx 更新与自动更新

```powershell
npx skills update --global --yes
```

Windows 每周自动更新：

```powershell
schtasks /Create /SC WEEKLY /D SUN /TN "CCFA Skills Update" /TR "cmd.exe /c npx skills update --global --yes" /ST 09:00 /F
```

macOS/Linux 每周自动更新：

```bash
(crontab -l 2>/dev/null; echo '0 9 * * 1 cd "$HOME" && /usr/bin/env npx skills update --global --yes >> "$HOME/.ccfa-skills-update.log" 2>&1') | crontab -
```

更新后检查 skill 列表；若仍显示旧内容，再重启 Codex。单独复制的相邻资源需从同一版本同步；本地 clone 的 `--copy` 安装也需要刷新安装副本，见[自动更新说明](AUTO_UPDATE.md)。

## 稳定 clone 方案

需要审阅源码、固定版本或自行修改时，可从稳定 clone 安装：

```powershell
git clone https://github.com/mikubaka88/CCFA-Skills.git
Set-Location CCFA-Skills
git pull --ff-only
npx skills add . --global --agent codex --skill '*' --yes --copy
```

不要只复制 `SKILL.md`；`references/`、`scripts/`、`resources/` 与 `ccf-common` 都是家族的一部分。部分模式还读取相邻 skill 的参考文件，以及仓库根目录的 `ccf-latex-templates/`。安装器若仅复制 skill 目录，须在实际安装根目录保留相同的相邻资源关系；只在源码 clone 中存在模板不足以保证安装副本可用。复制完成后执行[相邻资源补齐命令](../INSTALLATION_MATRIX.zh-CN.md#sibling-resources)。后续更新须先拉取仓库，再重新执行安装与资源复制；仅 `git pull` 不会更新 `--copy` 副本。

不同版本的 `skills` CLI 可能使用 `~/.agents/skills` 或 `$CODEX_HOME/skills` 等位置。请用 `npx skills list --global --agent codex` 核对实际安装目录。
