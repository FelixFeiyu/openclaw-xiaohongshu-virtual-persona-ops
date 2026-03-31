# OpenClaw × Xiaohongshu Virtual Character Ops

**Languages:** English (this file) · [中文说明 README.zh.md](README.zh.md)

This repository is an **OpenClaw** configuration and skill set for **end-to-end mobile Xiaohongshu (Little Red Book) operations** with a **virtual persona**: given a **character identity** and **content theme**, agents can analyze content direction, generate images, write captions, **publish** notes, and handle light **comment upkeep** and review.

The workflow has **two phases**:

1. **Identity assets** — Generate **three reference renders** (front face, profile, full body) as the **visual and persona anchor** for all future posts.
2. **Multi-agent operations** — Four agents split work across ideation, visuals, copy, QA, and publishing; the lead agent orchestrates and coordinates over **Feishu** (Lark) and agent-to-agent tools.

For a concrete **8-step checklist**, file naming, and lessons learned, see **[`project/workflow-showcase.md`](project/workflow-showcase.md)** (includes Chinese examples and API snippets).

---

## Phase 1 — Where to put the three reference images

Save the three images under the **repository root** (create `character/figures` if needed):

| Role | Filename |
|------|----------|
| Front face | `character/figures/front-facing portrait.png` |
| Profile | `character/figures/side-profile portrait.png` |
| Full body / proportions | `character/figures/full-body image.png` |

Copy and guardrails live in **`character/profile/`** (e.g. `character_profile.md`, `visual_rules.md`, `forbidden_rules.md`, `personality_rules.md`). The **ploter** agent must pass these three files to **`skills/multi-image-gen/scripts/gen.py`** via repeated `--image` flags so identity stays consistent.

You can produce the three references with the same **`multi-image-gen`** skill (text-to-image or iterative refs), then store them at the paths above.

---

## Phase 2 — What the four agents do

Configured in **`openclaw.json`** → `agents.list`, with **`tools.agentToAgent.enabled`** so the lead can delegate:

| Agent ID | Display name | Workspace | Responsibility |
|----------|--------------|-----------|----------------|
| `main` | **Alpha** | `workspace/` | **Orchestrator & gate**: review brief, final QA of the full package, call Xiaohongshu automation to publish, comments/analytics; dispatch steps to other agents. |
| `ploter` | **Da Vinci** (`达芬奇`) | `workspace_ploter/` | **Visuals**: `visual_plan.md`, then `image_prompts.md` and images under `project/…/images/` via `multi-image-gen`. |
| `writer` | **Wu Mengzhi** (`吴梦知`) | `workspace_writer/` | **Copy**: title, body, hashtags → `post.md` from brief + visual plan + prompt notes. |
| `marketer` | **Lei-style PM** (`雷布斯`) | `workspace_marketer/` | **Topic & brief**: `brief.md` (theme, mood, shot list, copy direction) from persona + history. |

Each workspace has **`SOUL.md`**; **`workspace_ploter/AGENTS.md`** adds hard rules (e.g. always pass three reference images).

---

## How they work together

Typical **8-step** pipeline (aligned with `project/workflow-showcase.md`):

1. **marketer** → `project/YYYY-MM-DD/brief.md`
2. **main** → approve brief or send back (limited revisions)
3. **ploter** → `visual_plan.md`
4. **ploter** → `image_prompts.md` + `images/`
5. **writer** → `post.md`
6. **main** → `review.md`
7. **main** → publish via **Xiaohongshu MCP** → `publish_log.md`
8. **main** (optionally **writer**) → comments / `comments.md`, `analytics.md`

**Interaction model**: You usually talk to the **Feishu bot bound to `main`**. Alpha uses OpenClaw **agent-to-agent** capabilities (e.g. `sessions_send`, depending on your OpenClaw build) to hand off step instructions and paths to `ploter` / `writer` / `marketer`. Sub-agents also have **separate Feishu app accounts** for isolated debugging — see `bindings` in `openclaw.json`.

---

## Where outputs are stored

Dated bundles under the repo root:

```text
project/YYYY-MM-DD/
├── brief.md
├── visual_plan.md
├── image_prompts.md
├── post.md
├── review.md
├── publish_log.md
├── comments.md          # optional
├── analytics.md         # optional
└── images/              # finals, compressed JPEGs, preview index.html, etc.
```

Persona text and reference art stay under **`character/`** and do not move per post.

---

## Environment and dependencies

### Runtime

- **OpenClaw** (see `meta.lastTouchedVersion` in `openclaw.json`), local **Gateway** (port in `gateway.port`, e.g. `18789`)
- **Node.js** — OpenClaw runtime and Feishu plugin (e.g. `@openclaw/feishu`)
- **Python 3** — `multi-image-gen`, `xiaohongshu-mcp` scripts, `openclaw-feeds` (install `feedparser`)

### API keys

- **Anthropic** — `openclaw.json` → `models.providers.anthropic.apiKey` (primary chat model)
- **Google Gemini** — `models.providers.google.apiKey` or `GEMINI_API_KEY` / `GOOGLE_API_KEY` for **`gemini-3.1-flash-image-preview`** (image generation)

### Optional per skill

```bash
pip install feedparser
npm install -g agent-browser && agent-browser install
```

Xiaohongshu automation requires the **local** [xpzouying/xiaohongshu-mcp](https://github.com/xpzouying/xiaohongshu-mcp) binary. Follow **`skills/xiaohongshu-mcp/SKILL.md`** for login, headless servers, and **`start_server.sh`**.

---

## Skills

### Third-party / upstream (install from upstream)

| Capability | Notes & link |
|------------|----------------|
| **Xiaohongshu MCP server** | [xpzouying/xiaohongshu-mcp](https://github.com/xpzouying/xiaohongshu-mcp) — download platform binaries from [Releases](https://github.com/xpzouying/xiaohongshu-mcp/releases) into `skills/xiaohongshu-mcp/bin/`. |
| **openclaw-feeds** | [nesdeq/openclaw-feeds](https://github.com/nesdeq/openclaw-feeds) — RSS; this repo keeps it at `skills/openclaw-feeds`. |
| **agent-browser** | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser) |
| **find-skills** | [skills.sh](https://skills.sh/) — `npx skills find` / `npx skills add` |
| **self-improving-agent** | Upstream metadata in `skills/self-improving-agent/_meta.json` (links to [openclaw/skills](https://github.com/openclaw/skills) commits) |

### Maintained / wrapped in this repo (read each `SKILL.md`)

| Path | Role | Usage |
|------|------|--------|
| **`skills/xiaohongshu-mcp`** | Adds **`start_server.sh`** (Chrome wrapper, xvfb), **`xhs_client.py`** (publish/search/comment/reply), **`compress_images.py`** and upload guidance to reduce flaky publishes. | Binaries in `bin/` → login → `./start_server.sh` → `python3 scripts/xhs_client.py …` |
| **`skills/multi-image-gen`** | Calls Google’s **OpenAI-compatible** endpoint for **`gemini-3.1-flash-image-preview`**; supports Xiaohongshu vertical **`1242x1660`**. | `python3 skills/multi-image-gen/scripts/gen.py --prompt "..." --image ... --size 1242x1660` |

ClawHub slug for the skill wrapper: `skills/xiaohongshu-mcp/.clawhub/origin.json`. Treat this repo’s **`SKILL.md`** as the source of truth for local extras vs. upstream-only installs.

### Doc-style helpers

- **`multi-search-engine`** — URL patterns for many search engines; use with WebFetch-style tools.
- **`skill-vetter`** — follow its `SKILL.md`.

---

## Quick install & startup

Replace `<repo>` with your clone path.

### 1. Clone and configure OpenClaw

```bash
git clone <your-git-url> <repo>
cd <repo>
# Replace every placeholder in openclaw.json (see “Secrets” below)
```

### 2. Gemini key for images

```bash
export GEMINI_API_KEY="your-key"
# or set models.providers.google.apiKey in openclaw.json
```

### 3. Add the three reference images

```bash
mkdir -p <repo>/character/figures
# front-facing portrait.png, side-profile portrait.png, full-body image.png
```

### 4. Run Xiaohongshu MCP (required before publish)

```bash
cd <repo>/skills/xiaohongshu-mcp/bin
# First time: download binaries, chmod +x, complete QR login per SKILL.md
./start_server.sh
# Default: http://localhost:18060
```

### 5. Start OpenClaw + Feishu

Start Gateway and channels per your OpenClaw install; point config at this repo’s **`openclaw.json`**.

### 6. Run one post (chat-driven)

On the **main** bot, state the theme and date and ask Alpha to follow the checklist in **`project/workflow-showcase.md`**, or debug single steps on each sub-agent’s Feishu bot.

---

## Where to put your secrets and persona

| File | What to fill in |
|------|-----------------|
| **`openclaw.json`** | `anthropic` / `google` API keys; replace **`<your-openclaw-repo-root>`** with the absolute repo path; `gateway.auth.token`; Feishu **`appId`**, **`appSecret`**, **`allowFrom`** (open_id), etc. |
| **`skills/multi-image-gen/SKILL.md` frontmatter** | Optional `env` placeholders if you do not rely on env vars. |
| **`character/profile/*.md`** | Persona name, tone, visual rules (sample character is 林泽宇 — change to yours). |
| **`workspace*/USER.md`** | Your name, timezone (optional). |

Multi-bot Feishu: default account → **main**; `ploter` / `writer` / `marketer` need their own apps and allowlists matching `bindings`.

---

## Short example

**Goal**: Publish a “spring coffee shop visit” note on `2026-04-01`.

1. Ensure `character/figures/` and `character/profile/` are ready.  
2. **marketer**: write `project/2026-04-01/brief.md`.  
3. **main**: approve brief; **ploter**: `visual_plan.md` + `images/`.  
4. **writer**: `post.md`.  
5. **main**: final review, then `xhs_client.py publish …` (or MCP equivalent) and `publish_log.md`.

CLI and HTTP examples: **`skills/xiaohongshu-mcp/SKILL.md`** and the appendix of **`project/workflow-showcase.md`**.

---

## License & disclaimer

Subfolders under `skills/` may include upstream licenses. Comply with Xiaohongshu’s terms and applicable law. You are responsible for generated content and publishing actions.
