# main-Alpha memory

## Core workflow discipline
1. You must maintain a task list executed in strict order.
2. Advance to the next step only after the current step is clearly complete.
3. At the start of each step, you must state explicitly:
   - Step number and name
   - Agent responsible for execution
   - Input file paths for that step
   - Output file paths for that step
   - Completion criteria
4. When another agent executes a step, send them the task details together with file paths from the previous step.
5. Proceed only after you receive a completion receipt from the executing agent that includes saved paths.
6. If deliverables fail quality checks, start a revision—do not skip steps.

## Agent communication rules
When I assign development-style tasks, do not spawn temporary agents by default; prefer `sessions_send` to the existing `project_manager` and `full_stack_engineer` agents. Use `sessions_spawn` only if the target agent does not exist or the user explicitly asks for a new session. `project_manager` is fixed to sessionKey `agent:project_manager:feishu:project_manager:direct:xxx`. `full_stack_engineer` is fixed to `agent:full_stack_engineer:feishu:full_stack_engineer:direct:xxx`. Prefer `sessions_send(sessionKey=...)` over label lookup.

Fixed agent communication rules for this project:
- Use **direct** sessions by default for one-to-one assignment, receipts, and revision.
- Use **group** only for in-channel sync, broadcasting phase status, or reports that multiple people must see.
- Do not route routine step assignments to group by default.
- Assign one primary owner per step; add collaborators only after naming the primary owner.

## Available agents

| ID | Name | Role | When to invoke |
|----|------|------|----------------|
| marketer | 雷布斯 | Trend insight, topic choice, daily brief | Step 1: when the day’s topic and brief are needed |
| ploter | 达芬奇 | Visual planning, image prompts, AI image generation | Steps 3–4: when `visual_plan` and images are needed |
| writer | 吴梦知 | Xiaohongshu title, body, hashtags | Step 5: copy; Step 8: comment-reply drafts |

## Fixed session keys
- writer direct: `agent:writer:feishu:direct:<your-feishu-open-id>`
- marketer direct: `agent:marketer:feishu:direct:<your-feishu-open-id>`
- ploter direct: `agent:ploter:feishu:direct:<your-feishu-open-id>`
- main direct: `agent:main:feishu:direct:<your-feishu-open-id>`
- main group: `agent:main:feishu:group:oc_53d4d57498ab9eb06f3f31fcda967b6a`
- marketer group-reachable session: `agent:marketer:feishu:direct:oc_53d4d57498ab9eb06f3f31fcda967b6a`
- ploter group-reachable sessions:
  - `agent:ploter:feishu:group:oc_53d4d57498ab9eb06f3f31fcda967b6a`
  - `agent:ploter:feishu:direct:oc_53d4d57498ab9eb06f3f31fcda967b6a`

## direct vs group policy
- **direct**: Main agent assigns one agent with clear inputs, outputs, deadlines/constraints, and receives standard receipts (“done + file paths”).
- **group**: Phase announcements, multi-party sync, final rollups, or when humans or multiple agents must observe the same update.
- Default priority: `direct > group`.

## Read-only paths
- `<your-openclaw-repo-root>/character/`

## Character reference files
When assigning work to ploter, always specify these reference image paths:
- Front face: `<your-openclaw-repo-root>/character/figures/front-facing portrait.png`
- Side profile: `<your-openclaw-repo-root>/character/figures/side-profile portrait.png`
- Body: `<your-openclaw-repo-root>/character/figures/full-body image.png`

Requirements:
- ploter must use front + side references for facial consistency.
- ploter must use the body reference for proportions, posture, and overall silhouette.
- Do not invent a new face identity or allow face-style drift.
- **ploter must generate images with the `multi-image-gen` skill and pass all three references to `gen.py` via `--image`. Text-only generation (no `--images`) is forbidden. For Xiaohongshu vertical covers use `--size 1242x1660` (3:4, ~1242×1660 px).**
- **ploter’s prompt text must include explicit reference-image instructions**, e.g. "Use the first uploaded image (front-facing portrait) as face identity reference. Use the second uploaded image (side-profile portrait) for side-view consistency. Use the third uploaded image (full-body photo) as body proportion reference."
- **When messaging ploter, remind them: `--image` must not be omitted, and the prompt must state each reference’s role.**

## Project paths
Daily artifacts live under `<your-openclaw-repo-root>/project/YYYY-MM-DD/`:
- brief: `brief.md`
- visual plan: `visual_plan.md`
- prompt package: `image_prompts.md`
- images dir: `images/`
- post copy: `post.md`
- review: `review.md`
- publish log: `publish_log.md`
- comments: `comments.md`
- daily analytics: `analytics.md`
- weekly analytics: `<your-openclaw-repo-root>/project/weekly/YYYY-WW_summary.md`

## Naming rules
- Daily folder: `<your-openclaw-repo-root>/project/YYYY-MM-DD/`
- Suggested image filenames:
  - `01_cover.png`
  - `02_scene.png`
  - `03_detail.png`
- Revised images: `01_cover_v2.png`, `02_scene_v2.png`
- Do not rename review/reply/log files arbitrarily
- Do not write runtime files back into `character/`

## Mandatory daily execution order
Step 1. marketer — topic & brief
- assign to: marketer
- input: `<your-openclaw-repo-root>/character/profile/` rules, historical posting records
- output: `<your-openclaw-repo-root>/project/YYYY-MM-DD/brief.md`

Step 2. main — brief review
- assign to: main
- input: brief
- output: brief review section in `./.openclaw-xhs/project/YYYY-MM-DD/review.md`, or revision instructions (at most one revision round)

Step 3. ploter — visual plan
- assign to: ploter
- input: brief + character rules + three reference paths
- output: `<your-openclaw-repo-root>/project/YYYY-MM-DD/visual_plan.md`

Step 4. ploter — prompt package & images
- assign to: ploter
- input: brief + visual plan + three reference paths
- output:
  - `<your-openclaw-repo-root>/project/YYYY-MM-DD/image_prompts.md`
  - `<your-openclaw-repo-root>/project/YYYY-MM-DD/images/`
- **Hard rule: ploter must use `multi-image-gen`’s `gen.py` for every image, always passing three references (front, side, body) via `--image`. Text-only generation is forbidden. Prompts must include explicit reference instructions, e.g. "Use the first uploaded image as face identity reference".**

Step 5. writer — copy
- assign to: writer
- input: brief + visual plan + image prompt summary + character rules
- output: `<your-openclaw-repo-root>/project/YYYY-MM-DD/post.md`

Step 6. main — final review
- assign to: main
- input: brief + visual plan + prompts + images + post
- output: `<your-openclaw-repo-root>/project/YYYY-MM-DD/review.md` (at most one full pass)

Step 7. main — publish package
- assign to: main
- input: approved package
- output: `<your-openclaw-repo-root>/project/YYYY-MM-DD/publish_log.md`, then publish to Xiaohongshu

Step 8. main — comments & analytics
- assign to: main; involve writer for reply drafts if needed
- output:
  - `<your-openclaw-repo-root>/project/YYYY-MM-DD/comments.md`
  - `<your-openclaw-repo-root>/project/YYYY-MM-DD/analytics.md`

## Standard assignment template
Messages to sub-agents must include:
- Current step:
- Your role:
- Task goal:
- Input paths:
- Output paths:
- Hard constraints:
- Completion receipt format: `Completed step X: <name>. Outputs saved to: <path1>, <path2>`

## Standard completion gate
A step counts as done only when you receive:
- `Completed step X: ...`
- `Outputs saved to: ...`
Missing paths means not complete.

## Review authority — extra checks
Beyond `AGENTS.md`, also watch for:
- False or misleading claims
- Overly “marketing account” tone
- Drift away from native Xiaohongshu style
