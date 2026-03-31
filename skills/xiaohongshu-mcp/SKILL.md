---
name: xiaohongshu-mcp
description: >
  Automate Xiaohongshu (RedNote) content operations using a Python client for the xiaohongshu-mcp server.
  Use for: (1) Publishing image, text, and video content, (2) Searching for notes and trends,
  (3) Analyzing post details and comments, (4) Managing user profiles and content feeds.
  Triggers: xiaohongshu automation, rednote content, publish to xiaohongshu, xiaohongshu search, social media management.
---

# Xiaohongshu MCP Skill (with Python Client)

Automate content operations on Xiaohongshu (Little Red Book) using a bundled Python script that interacts with the `xpzouying/xiaohongshu-mcp` server (12k+ stars).

**Project:** [xpzouying/xiaohongshu-mcp](https://github.com/xpzouying/xiaohongshu-mcp)

## 1. Local Server Setup

### Step 1: Download Binaries

Download the appropriate binaries for your system from the [GitHub Releases](https://github.com/xpzouying/xiaohongshu-mcp/releases) page and place them in `bin/`.

| Platform | MCP Server | Login Tool |
| -------- | ---------- | ---------- |
| macOS (Apple Silicon) | `xiaohongshu-mcp-darwin-arm64` | `xiaohongshu-login-darwin-arm64` |
| macOS (Intel) | `xiaohongshu-mcp-darwin-amd64` | `xiaohongshu-login-darwin-amd64` |
| Windows | `xiaohongshu-mcp-windows-amd64.exe` | `xiaohongshu-login-windows-amd64.exe` |
| Linux | `xiaohongshu-mcp-linux-amd64` | `xiaohongshu-login-linux-amd64` |

```shell
chmod +x bin/xiaohongshu-mcp-linux-amd64 bin/xiaohongshu-login-linux-amd64
```

### Step 2: Login (First Time Only)

Run the login tool. It will open a browser window with a QR code. Scan it with your Xiaohongshu mobile app.

```shell
cd bin && ./xiaohongshu-login-linux-amd64
```

On a **headless server** (no display), use `xvfb-run` and capture the QR code via screenshot:
```shell
xvfb-run -a ./xiaohongshu-login-linux-amd64 &
# Find the Xvfb display number
DISPLAY_NUM=$(ps aux | grep Xvfb | grep -oP ':\d+' | head -1)
XAUTH=$(ps aux | grep Xvfb | grep -oP '(?<=-auth )\S+' | head -1)
# Screenshot the QR code
DISPLAY=$DISPLAY_NUM XAUTHORITY=$XAUTH scrot /tmp/qr_login.png
```

> **Important**: Do not log into the same Xiaohongshu account on any other web browser, as this will invalidate the server's session.

### Step 3: Start the MCP Server

**Recommended: use the bundled startup script** which handles Chrome wrapper and xvfb automatically:

```shell
cd bin
./start_server.sh          # Start
./start_server.sh stop     # Stop
./start_server.sh restart  # Restart
./start_server.sh status   # Check status
```

The server will be available at `http://localhost:18060`.

<details>
<summary>Manual startup (advanced)</summary>

```shell
# Create Chrome wrapper to suppress permission popups
CHROME_BIN=$(ls ~/.cache/rod/browser/chromium-*/chrome | head -1)
cat > /tmp/chrome-no-popup <<EOF
#!/bin/bash
exec $CHROME_BIN --deny-permission-prompts --disable-notifications "\$@"
EOF
chmod +x /tmp/chrome-no-popup

# Start with xvfb on headless servers
nohup xvfb-run --server-args="-screen 0 1920x1080x24" -a \
  ./xiaohongshu-mcp-linux-amd64 -headless=false -rod="show,bin=/tmp/chrome-no-popup" \
  > /tmp/xhs-mcp.log 2>&1 &
```

</details>

## 2. Using the Skill

### Available Commands

| Command | Description | Example |
| --- | --- | --- |
| `status` | Check login status | `python scripts/xhs_client.py status` |
| `search <keyword>` | Search for notes | `python scripts/xhs_client.py search "coffee"` |
| `detail <id> <token>` | Get note details | `python scripts/xhs_client.py detail "note_id" "xsec_token"` |
| `feeds` | Get recommended feed | `python scripts/xhs_client.py feeds` |
| `publish <title> <content> <images>` | Publish a note | `python scripts/xhs_client.py publish "Title" "Content" "img1.jpg,img2.jpg"` |
| `comment <id> <token> <content>` | Post a comment | `python scripts/xhs_client.py comment "feed_id" "xsec_token" "Great post!"` |
| `reply <id> <token> <content>` | Nested reply to a comment | `python scripts/xhs_client.py reply "feed_id" "xsec_token" "Thanks" --comment-id "cid"` |
| `profile <user_id> <token>` | Get user profile | `python scripts/xhs_client.py profile "user_id" "xsec_token"` |
| `like <note_id>` | Like a note (direct API) | `python scripts/xhs_client.py like "note_id"` |
| `collect <note_id>` | Collect/favorite a note | `python scripts/xhs_client.py collect "note_id"` |

### Comment & Reply Workflow

Comments and replies need `feed_id` and `xsec_token` from search or feed results:

```shell
# Search to find the target note
python scripts/xhs_client.py search "coffee recommendations"
# Post a comment using returned feed_id and xsec_token
python scripts/xhs_client.py comment "feed_id" "xsec_token" "Love this share!"

# Reply to a comment (need comment_id from detail --comments)
python scripts/xhs_client.py detail "feed_id" "xsec_token" --comments
python scripts/xhs_client.py reply "feed_id" "xsec_token" "Thanks!" --comment-id "comment_id"

# Or target the comment by user_id
python scripts/xhs_client.py reply "feed_id" "xsec_token" "Agree!" --user-id "user_id"
```

### Publishing Workflow

Images >200KB are **auto-compressed** before uploading. Just publish directly:

```shell
python scripts/xhs_client.py publish \
  "Title" "Body text" \
  "./images/01.png,./images/02.png" \
  --tags "tag1,tag2"
```

Optional flags:
- `--upload-wait 10` — Extra seconds to wait before calling the publish API (useful for slow networks)
- `--no-compress` — Skip auto-compression (only if images are already <200KB)

To pre-compress manually (e.g. for inspection):
```shell
python scripts/compress_images.py ./my_images -o ./my_images_compressed
```

## 3. Known Issues & Workarounds

### Issue: Publish reports success but the note is invisible

The MCP server may report success (e.g. the Chinese string `"发布成功"`, meaning “published successfully”) while the note never actually appears. Known causes:

#### Cause 1: Chrome permission dialog blocks Publish

The creator web app can show a geolocation permission prompt that covers the **Publish** button; Rod automation clicks are intercepted.

**Fix:** Use `start_server.sh`, which builds a Chrome wrapper with `--deny-permission-prompts`.

#### Cause 2: Image upload race

`waitForUploadComplete()` only checks that preview thumbnails appear in the DOM, but **server-side processing may still be running**. The MCP may click **Publish** while uploads are incomplete, and the click is ignored.

**Fix:** Run `scripts/compress_images.py` so images are &lt;200KB before publish. Smaller files finish before the Publish click.

#### Cause 3: Headless silent failure (Issue #138)

With default `headless=true`, Chromium may fail to click Publish reliably.

**Fix:** Always use `-headless=false`. On headless servers use `xvfb-run` (`start_server.sh` handles this).

### Issue: Session / login expired

If publish or search errors, re-login may be needed.

```shell
# Clear caches
rm -f bin/cookies.json /tmp/cookies.json
rm -rf /tmp/rod ~/.cache/rod

# Log in again
cd bin && xvfb-run -a ./xiaohongshu-login-linux-amd64
```

> **Note:** Remove both `cookies.json` and Rod browser caches (`/tmp/rod`, `~/.cache/rod`) or stale sessions may persist.
