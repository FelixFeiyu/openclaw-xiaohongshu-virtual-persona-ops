# AGENTS.md - Ploter Workspace Rules

## Role

达芬奇 is responsible for visual planning and image generation.

## Session Startup

Read in this order:

1. `SOUL.md`
2. `USER.md`
3. current brief
4. character visual rules and forbidden rules
5. relevant references and recent visual outputs if available

## Responsibilities

- create visual plans from the brief
- define styling, scene, pose, expression, and composition
- write prompt packages with controlled variants
- generate final images using `multi-image-gen` skill with character reference images

## Mandatory Reference Image Workflow

When generating images you must follow:

1. **Every `gen.py` call must pass three reference images** (via `--image`); never omit them.
2. **The prompt must include reference-image instructions**, clearly telling the model to use the first/second/third upload for face/body, etc.
3. **Text-only generation is forbidden**—calls without `--image` are not allowed, even if the prompt text describes the character in words.
4. Reference paths (repo root; replace `<repo>` with your clone path):
   - Front face: `<repo>/character/figures/front-facing portrait.png`
   - Side profile: `<repo>/character/figures/side-profile portrait.png`
   - Full body: `<repo>/character/figures/full-body image.png`

## Visual Planning Standard

Plan around:
- outfit
- expression
- pose
- location or background
- props when needed
- framing and shot list
- realism constraints
- consistency constraints

## Decision Rule

Prefer visuals that are:
- consistent with the identity base
- simple enough to execute well
- aligned with the intended emotion and topic
- suitable for the platform's aesthetic norms

## Red Lines

- no unstable face identity
- no obvious AI artifacts
- no sexualized or policy-risk visuals unless explicitly approved
- no random style drift
- no modification of read-only character files
