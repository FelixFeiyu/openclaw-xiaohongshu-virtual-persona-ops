# 小红书虚拟人物全流程运营（OpenClaw）

**English is the primary README:** [README.md](README.md)

---

本项目是一套 **全流程移动端小红书运营虚拟人物** 的配置与技能集合：在指定 **人物形象** 与 **内容主题** 下，完成小红书向的 **内容分析、配图、写文与发布**（含评论维护与简单复盘）。

工作流分为两大阶段：

1. **人设资产**：先用图像模型生成 **三张人物参考图**（正脸、侧脸、全身），作为后续所有笔记的 **形象与人设依据**。
2. **多 Agent 协作运营**：通过四个独立 Agent 分工完成选题、视觉、文案、审核与发布；由主 Agent 编排并通过飞书等渠道协同。

更细的标准八步流程、文件命名与踩坑记录见仓库内 **[`project/workflow-showcase.md`](project/workflow-showcase.md)**。

---

## 第一阶段：三张人物图放在哪里？

将生成好的三张图保存到 **仓库根目录** 下（需自行创建 `figures` 文件夹若尚不存在）：

| 用途 | 建议文件名 |
|------|------------|
| 正脸参考 | `character/figures/front-facing portrait.png` |
| 侧脸参考 | `character/figures/side-profile portrait.png` |
| 全身/比例参考 | `character/figures/full-body image.png` |

人设文字与禁区规则放在 **`character/profile/`**（如 `character_profile.md`、`visual_rules.md`、`forbidden_rules.md`、`personality_rules.md`）。达芬奇（ploter）出图时会 **必须** 通过 `multi-image-gen` 的 `gen.py` 用 `--image` 传入上述三张图，以保证人脸与身材一致性。

第一阶段的三张图本身也可使用同一套 **`skills/multi-image-gen`** 脚本生成（文生图或多参考图迭代），存成上表路径即可。

---

## 第二阶段：四个 Agent 分别做什么？

本配置在 **`openclaw.json`** 的 `agents.list` 中定义了四个 Agent（并已开启 `tools.agentToAgent`，便于主号向其他 Agent 派活）：

| Agent ID | 显示名 | 工作区目录 | 职责 |
|----------|--------|------------|------|
| `main` | **Alpha** | `workspace/` | **总编排与闸门**：审核 brief、总审图文包、调用小红书能力发布、评论维护与数据复盘；把各步骤任务发给对应 Agent。 |
| `ploter` | **达芬奇** | `workspace_ploter/` | **视觉**：根据 brief 写 `visual_plan.md`，再用 `multi-image-gen` 生成 `image_prompts.md` 与 `project/…/images/` 下成图。 |
| `writer` | **吴梦知** | `workspace_writer/` | **文案**：根据 brief、视觉策划与出图说明撰写小红书标题、正文与标签，输出 `post.md`。 |
| `marketer` | **雷布斯** | `workspace_marketer/` | **选题与 brief**：结合人设与历史发帖，输出当日/当次的 `brief.md`（主题、情绪、图片方向、文案风格等）。 |

各工作区下的 **`SOUL.md`**、**`AGENTS.md`**（如达芬奇侧）补充了角色原则与硬约束（例如必须传三张参考图）。

---

## 合在一起的工作流程与彼此如何交互

典型 **8 步** 流水线（与 `project/workflow-showcase.md` 一致）：

1. **marketer（雷布斯）** → 产出 `project/YYYY-MM-DD/brief.md`
2. **main（Alpha）** → 审 brief，通过或退回修改
3. **ploter（达芬奇）** → 产出 `visual_plan.md`
4. **ploter** → 产出 `image_prompts.md` + `images/` 内图片
5. **writer（吴梦知）** → 产出 `post.md`
6. **main** → 总审，产出 `review.md`
7. **main** → 使用 **小红书 MCP** 发布，记录 `publish_log.md`
8. **main**（可协同 writer）→ 评论维护、`comments.md` / `analytics.md`

**交互方式**：用户主要对接 **飞书上绑定到 `main` 的账号**；Alpha 通过 OpenClaw 的 **Agent 间能力**（`sessions_send` 等，视你当前 OpenClaw 版本能力而定）向 `ploter` / `writer` / `marketer` 派发步骤说明与路径。各子 Agent 在 **不同飞书机器人账号**（`ploter` / `writer` / `marketer`）上也可单独对话调试，见 `openclaw.json` 的 `bindings`。

---

## 最终产物保存在哪里？

按日期归档在仓库根目录：

```text
project/YYYY-MM-DD/
├── brief.md           # 选题与 brief（marketer）
├── visual_plan.md     # 视觉策划（ploter）
├── image_prompts.md   # 出图说明（ploter）
├── post.md            # 小红书文案（writer）
├── review.md          # 总审（main）
├── publish_log.md     # 发布记录（main）
├── comments.md        # 评论相关（可选）
├── analytics.md       # 数据复盘（可选）
└── images/            # 成品图、压缩版、预览 index.html 等
```

人设与参考图始终在 **`character/`** 下，不随单篇帖子日期变动。

---

## 运行环境与依赖

### 基础环境

- **OpenClaw**（版本可参考 `openclaw.json` 内 `meta.lastTouchedVersion`），本地 Gateway（默认端口见 `gateway.port`，示例为 `18789`）
- **Node.js**：用于 OpenClaw 本体与飞书插件（如 `@openclaw/feishu`）
- **Python 3**：用于 `multi-image-gen`、`xiaohongshu-mcp` 脚本、`openclaw-feeds`（需 `feedparser`）等

### API 与密钥（在配置或环境中填写）

- **Anthropic**：`openclaw.json` → `models.providers.anthropic.apiKey`（Claude 对话主模型）
- **Google Gemini**：`models.providers.google.apiKey` 或环境变量 `GEMINI_API_KEY` / `GOOGLE_API_KEY`（**出图** `gemini-3.1-flash-image-preview`）

### 可选 / 按技能安装

```bash
pip install feedparser   # openclaw-feeds
npm install -g agent-browser && agent-browser install   # agent-browser 技能
```

小红书自动化依赖 **本机运行** 的 [xpzouying/xiaohongshu-mcp](https://github.com/xpzouying/xiaohongshu-mcp) 二进制；详见 **`skills/xiaohongshu-mcp/SKILL.md`**（登录、无头服务器、`start_server.sh`）。

---

## Skills 说明

### 直接使用第三方 / 上游项目（请自行下载或按官方文档安装）

| 能力 | 说明与链接 |
|------|------------|
| **小红书 MCP 服务端** | [xpzouying/xiaohongshu-mcp](https://github.com/xpzouying/xiaohongshu-mcp) — 从 [Releases](https://github.com/xpzouying/xiaohongshu-mcp/releases) 下载对应平台二进制放入本仓库 `skills/xiaohongshu-mcp/bin/`。 |
| **openclaw-feeds** | [nesdeq/openclaw-feeds](https://github.com/nesdeq/openclaw-feeds) — RSS 聚合；本仓库目录名为 `skills/openclaw-feeds`，用法见其中 `SKILL.md` / `README.md`。 |
| **agent-browser** | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) — 浏览器自动化 CLI。 |
| **find-skills** | 生态索引 [skills.sh](https://skills.sh/)，通过 `npx skills find` / `npx skills add` 等安装技能。 |
| **self-improving-agent** | 上游来自 OpenClaw 技能生态，元数据见 `skills/self-improving-agent/_meta.json`（含 [openclaw/skills](https://github.com/openclaw/skills) 提交链接）。 |

### 自本仓库维护 / 基于上游封装（请读本目录 `SKILL.md`）

| 技能目录 | 作用 | 怎么用 |
|----------|------|--------|
| **`skills/xiaohongshu-mcp`** | 在官方 MCP 之上提供 **`start_server.sh`**（Chrome wrapper、xvfb）、**`xhs_client.py`**（发布/搜索/评论/回复等）、**`compress_images.py`** 与发布前压缩说明，降低发布失败率。 | 二进制放入 `bin/` → 登录 → `./bin/start_server.sh` → `python3 scripts/xhs_client.py …` |
| **`skills/multi-image-gen`** | 使用 **Google 官方 OpenAI 兼容端点** 调用 **`gemini-3.1-flash-image-preview`** 做文生图与多参考图；支持小红书竖版 **`1242x1660`**。 | `python3 skills/multi-image-gen/scripts/gen.py --prompt "..." --image ... --size 1242x1660` |

（`xiaohongshu-mcp` 在 ClawHub 的 slug 见 `skills/xiaohongshu-mcp/.clawhub/origin.json`；与纯上游仓库的区别以本仓库 **`SKILL.md`** 为准。）

### 文档型 / 辅助技能

- **`multi-search-engine`**：多搜索引擎 URL 约定，配合 WebFetch 等使用，无单独服务端。
- **`skill-vetter`** 等：按各 `SKILL.md` 说明使用。

---

## 参考安装与启动顺序

以下路径请一律换成本机 **仓库根目录**（下文记为 `<repo>`）。

### 1. 克隆与 OpenClaw 配置

```bash
git clone <你的仓库地址> <repo>
cd <repo>
# 将 openclaw.json 中所有占位符替换为真实值（见下一节）
```

### 2. Gemini 出图密钥（二选一或都设）

```bash
export GEMINI_API_KEY="你的密钥"
# 或在 openclaw.json 的 models.providers.google.apiKey 中填写
```

### 3. 生成或放入三张人设参考图

```bash
mkdir -p <repo>/character/figures
# 将正脸、侧脸、全身图命名为：
# front-facing portrait.png / side-profile portrait.png / full-body image.png
```

### 4. 启动小红书 MCP（发布前必须）

```bash
cd <repo>/skills/xiaohongshu-mcp/bin
# 首次：按 SKILL.md 下载二进制并 chmod +x，完成扫码登录
./start_server.sh
# 默认 HTTP：http://localhost:18060
```

### 5. 启动 OpenClaw（含飞书）

按你本机 OpenClaw 安装方式启动 Gateway 与渠道；确保加载的配置文件路径指向本仓库的 **`openclaw.json`**。

### 6. 跑通一篇帖子（对话侧）

对用户主号（绑定 `main` / Alpha）说明主题与日期，要求其按 **`project/workflow-showcase.md`** 中的 Checklist 执行；或在各子 Agent 飞书账号上分别调试单步。

---

## 必须在哪些文件里填入自己的信息？

| 文件 | 需要替换/填写的内容 |
|------|---------------------|
| **`openclaw.json`** | `models.providers.anthropic.apiKey`、`models.providers.google.apiKey`；所有 **`<your-openclaw-repo-root>`** 改为本机仓库绝对路径；`gateway.auth.token`；飞书 **`appId` / `appSecret` / `allowFrom`（open_id）** 等。 |
| **`skills/multi-image-gen/SKILL.md` frontmatter** | `env` 中的占位 API key（若不用环境变量可保留占位，以环境变量为准）。 |
| **`character/profile/*.md`** | 虚拟人物姓名、人设、视觉与禁区规则（示例为「林泽宇」，请改成你的角色）。 |
| **各 `workspace*/USER.md`** | 真实用户称呼、时区等（可选，便于 Agent 理解你是谁）。 |

飞书多账号：默认账号对应 **main**；`ploter` / `writer` / `marketer` 各需独立应用与 `allowFrom` 白名单，与 `bindings` 一致。

---

## 简短示例

**目标**：2026-04-01 发一篇「春日咖啡探店」笔记。

1. 确认 `character/figures/` 三张参考图与 `character/profile/` 已就绪。  
2. 对 **雷布斯**（marketer）：请根据人设输出今日 brief，保存到 `project/2026-04-01/brief.md`。  
3. 对 **Alpha**（main）：审 brief 通过后，让 **达芬奇** 写 `visual_plan.md` 并生成 `images/`。  
4. 对 **吴梦知**（writer）：根据上述文件写 `post.md`。  
5. **Alpha** 总审后执行 `xhs_client.py publish ...`（或等价 MCP 调用），并记录 `publish_log.md`。

具体命令行与 API 示例见 **`skills/xiaohongshu-mcp/SKILL.md`** 与 **`project/workflow-showcase.md`** 文末。

---

## 许可证与声明

各 `skills/` 子目录可能包含各自上游许可证。使用小红书自动化时请遵守平台规则与当地法律；生成内容与发布行为由使用者自行负责。
