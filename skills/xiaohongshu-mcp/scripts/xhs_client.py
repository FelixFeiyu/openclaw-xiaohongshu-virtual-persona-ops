#!/usr/bin/env python3
"""
Xiaohongshu MCP Client - A Python client for xiaohongshu-mcp HTTP API.

Usage:
    python xhs_client.py <command> [options]

Commands:
    status              Check login status
    search <keyword>    Search notes by keyword
    detail <feed_id> <xsec_token>   Get note details
    feeds               Get recommended feed list
    publish <title> <content> <images>  Publish a note
    comment <feed_id> <xsec_token> <content>  Post a comment
    reply <feed_id> <xsec_token> <content>    Reply to a comment
    profile <user_id> <xsec_token>            Get user profile

Examples:
    python xhs_client.py status
    python xhs_client.py search "coffee recommendations"
    python xhs_client.py detail "abc123" "token456"
    python xhs_client.py feeds
    python xhs_client.py comment "feed_id" "xsec_token" "Love this share!"
    python xhs_client.py reply "feed_id" "xsec_token" "Thanks!" --comment-id "cid123"
    python xhs_client.py profile "user_id" "xsec_token"
"""

import argparse
import json
import os
import random
import sys
import tempfile
import time
import requests

BASE_URL = "http://localhost:18060"
TIMEOUT = 60
REPLY_TIMEOUT = 120
MAX_IMAGE_SIZE_KB = 200
DEFAULT_RETRIES = 3
ANTI_BOT_ERRORS = ["不可访问", "Isn't Available", "page not found", "频繁", "稍后再试"]
COOKIES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin", "cookies.json")


def _is_anti_bot_block(data):
    """Detect if the response indicates an anti-bot block."""
    error_msg = str(data.get("error", "")) + str(data.get("details", ""))
    return any(kw in error_msg for kw in ANTI_BOT_ERRORS)


def _request_with_retry(method, url, retries=DEFAULT_RETRIES, **kwargs):
    """HTTP request with retry + random delay on anti-bot blocks.

    On 5xx or detected anti-bot errors, waits a randomized interval
    (exponential backoff with jitter) and retries up to `retries` times.
    """
    kwargs.setdefault("timeout", TIMEOUT)
    last_data = None

    for attempt in range(1, retries + 1):
        if attempt > 1:
            delay = random.uniform(3, 6) * (2 ** (attempt - 2))
            print(f"⏳ Anti-bot cooldown: waiting {delay:.0f}s before retry {attempt}/{retries}...")
            time.sleep(delay)

        try:
            resp = requests.request(method, url, **kwargs)
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to MCP server.")
            sys.exit(1)

        if resp.status_code < 500:
            data = resp.json()
            if not _is_anti_bot_block(data):
                return data
            last_data = data
            print(f"⚠️  Anti-bot block detected (attempt {attempt}/{retries})")
        else:
            last_data = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {"error": resp.text}
            print(f"⚠️  Server error {resp.status_code} (attempt {attempt}/{retries})")

    print("❌ All retries exhausted. The page may be temporarily blocked by Xiaohongshu anti-bot.")
    return last_data


def check_status():
    """Check login status."""
    try:
        resp = requests.get(f"{BASE_URL}/api/v1/login/status", timeout=TIMEOUT)
        data = resp.json()
        if data.get("success"):
            login_info = data.get("data", {})
            if login_info.get("is_logged_in"):
                print(f"✅ Logged in as: {login_info.get('username', 'Unknown')}")
            else:
                print("❌ Not logged in. Please run the login tool first.")
        else:
            print(f"❌ Error: {data.get('error', 'Unknown error')}")
        return data
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP server. Make sure xiaohongshu-mcp is running on localhost:18060")
        sys.exit(1)


def search_notes(keyword, sort_by="综合", note_type="不限", publish_time="不限"):
    """Search notes by keyword with optional filters."""
    try:
        payload = {
            "keyword": keyword,
            "filters": {
                "sort_by": sort_by,
                "note_type": note_type,
                "publish_time": publish_time
            }
        }
        resp = requests.post(
            f"{BASE_URL}/api/v1/feeds/search",
            json=payload,
            timeout=TIMEOUT
        )
        data = resp.json()
        
        if data.get("success"):
            feeds = data.get("data", {}).get("feeds", [])
            print(f"🔍 Found {len(feeds)} notes for '{keyword}':\n")
            
            for i, feed in enumerate(feeds, 1):
                note_card = feed.get("noteCard", {})
                user = note_card.get("user", {})
                interact = note_card.get("interactInfo", {})
                
                print(f"[{i}] {note_card.get('displayTitle', 'No title')}")
                print(f"    Author: {user.get('nickname', 'Unknown')}")
                print(f"    Likes: {interact.get('likedCount', '0')} | Collects: {interact.get('collectedCount', '0')} | Comments: {interact.get('commentCount', '0')}")
                print(f"    feed_id: {feed.get('id')}")
                print(f"    xsec_token: {feed.get('xsecToken')}")
                print()
        else:
            print(f"❌ Search failed: {data.get('error', 'Unknown error')}")
        
        return data
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP server.")
        sys.exit(1)


def get_note_detail(feed_id, xsec_token, load_comments=False):
    """Get detailed information about a specific note."""
    try:
        payload = {
            "feed_id": feed_id,
            "xsec_token": xsec_token,
            "load_all_comments": load_comments
        }
        resp = requests.post(
            f"{BASE_URL}/api/v1/feeds/detail",
            json=payload,
            timeout=TIMEOUT
        )
        data = resp.json()
        
        if data.get("success"):
            note_data = data.get("data", {}).get("data", {})
            note = note_data.get("note", {})
            comments = note_data.get("comments", {})
            
            print(f"📝 Note Details:\n")
            print(f"Title: {note.get('title', 'No title')}")
            print(f"Author: {note.get('user', {}).get('nickname', 'Unknown')}")
            print(f"Location: {note.get('ipLocation', 'Unknown')}")
            print(f"\nContent:\n{note.get('desc', 'No content')}\n")
            
            interact = note.get("interactInfo", {})
            print(f"Likes: {interact.get('likedCount', '0')} | Collects: {interact.get('collectedCount', '0')} | Comments: {interact.get('commentCount', '0')}")
            
            comment_list = comments.get("list", [])
            if comment_list:
                print(f"\n💬 Top Comments ({len(comment_list)}):")
                for c in comment_list[:5]:
                    user_info = c.get("userInfo", {})
                    print(f"  - {user_info.get('nickname', 'Anonymous')}: {c.get('content', '')}")
        else:
            print(f"❌ Failed to get details: {data.get('error', 'Unknown error')}")
        
        return data
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP server.")
        sys.exit(1)


def get_feeds():
    """Get recommended feed list."""
    try:
        resp = requests.get(f"{BASE_URL}/api/v1/feeds/list", timeout=TIMEOUT)
        data = resp.json()
        
        if data.get("success"):
            feeds = data.get("data", {}).get("feeds", [])
            print(f"📋 Recommended Feeds ({len(feeds)} notes):\n")
            
            for i, feed in enumerate(feeds, 1):
                note_card = feed.get("noteCard", {})
                user = note_card.get("user", {})
                interact = note_card.get("interactInfo", {})
                
                print(f"[{i}] {note_card.get('displayTitle', 'No title')}")
                print(f"    Author: {user.get('nickname', 'Unknown')}")
                print(f"    Likes: {interact.get('likedCount', '0')}")
                print()
        else:
            print(f"❌ Failed to get feeds: {data.get('error', 'Unknown error')}")
        
        return data
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP server.")
        sys.exit(1)


def post_comment(feed_id, xsec_token, content, retries=DEFAULT_RETRIES):
    """Post a comment to a note, with auto-retry on anti-bot blocks."""
    payload = {
        "feed_id": feed_id,
        "xsec_token": xsec_token,
        "content": content
    }
    data = _request_with_retry(
        "POST", f"{BASE_URL}/api/v1/feeds/comment",
        retries=retries, json=payload
    )

    if data.get("success"):
        print(f"✅ Comment posted: {content}")
    else:
        print(f"❌ Comment failed: {data.get('error', 'Unknown error')}")

    return data


def _find_comment_id_by_user(client, note_id, user_id):
    """First top-level or sub-comment whose author matches user_id."""
    cursor = ""
    while True:
        res = client.get_note_comments(note_id, cursor)
        for comment in res.get("comments") or []:
            info = comment.get("user_info") or {}
            if info.get("user_id") == user_id:
                return comment.get("id")
            for sub in comment.get("sub_comments") or []:
                sinfo = sub.get("user_info") or {}
                if sinfo.get("user_id") == user_id:
                    return sub.get("id")
            sub_total = int(comment.get("sub_comment_count") or 0)
            loaded = len(comment.get("sub_comments") or [])
            if comment.get("sub_comment_has_more") and sub_total > loaded:
                sub_cursor = comment.get("sub_comment_cursor") or ""
                root_id = comment.get("id")
                while root_id:
                    sub_res = client.get_note_sub_comments(
                        note_id, root_id, num=30, cursor=sub_cursor
                    )
                    for sub in sub_res.get("comments") or []:
                        sinfo = sub.get("user_info") or {}
                        if sinfo.get("user_id") == user_id:
                            return sub.get("id")
                    if not sub_res.get("has_more"):
                        break
                    sub_cursor = sub_res.get("cursor") or ""
                    if not sub_res.get("comments"):
                        break

        if not res.get("has_more"):
            break
        cursor = res.get("cursor") or ""
        if not cursor and not (res.get("comments") or []):
            break
    return None


def reply_comment(feed_id, xsec_token, content, comment_id=None, user_id=None, retries=DEFAULT_RETRIES):
    """Nested reply to a comment by ID (same semantics as MCP comment/reply).

    Uses the signed XHS web API ``comment/post`` with ``target_comment_id`` and
    cookies from ``bin/cookies.json`` — no headless browser, so anti-bot page
    blocks on note URLs do not apply. ``xsec_token`` is kept for CLI parity
    with ``comment``/``detail``; auth comes from cookies.
    """
    _ = xsec_token  # CLI parity with comment/detail; auth uses cookies only
    if not comment_id and not user_id:
        print("❌ Must provide --comment-id or --user-id (at least one)")
        sys.exit(1)

    note_id = feed_id
    client = _load_xhs_client()
    target = comment_id
    if not target and user_id:
        print(f"🔍 Resolving comment_id for user_id={user_id}...")
        target = _find_comment_id_by_user(client, note_id, user_id)
        if not target:
            msg = f"No comment found from user {user_id}"
            print(f"❌ {msg}")
            return {"success": False, "error": msg}

    last_err = None
    extra_retry_kw = ["频繁", "稍后再试", "验证码", "Verify"]
    for attempt in range(1, retries + 1):
        if attempt > 1:
            delay = random.uniform(3, 6) * (2 ** (attempt - 2))
            print(f"⏳ Retry {attempt}/{retries} after {delay:.0f}s...")
            time.sleep(delay)
        try:
            result = client.comment_user(note_id, target, content)
            comment = result.get("comment", {}) if isinstance(result, dict) else {}
            print(f"✅ Reply posted to comment {target}: {content}")
            if comment.get("id"):
                print(f"   New comment ID: {comment['id']}")
            return {"success": True, "data": result}
        except Exception as e:
            last_err = str(e)
            retryable = attempt < retries and any(
                kw in last_err for kw in ANTI_BOT_ERRORS + extra_retry_kw
            )
            if retryable:
                print(f"⚠️  Attempt {attempt}/{retries}: {last_err}")
                continue
            print(f"❌ Reply failed: {last_err}")
            return {"success": False, "error": last_err}

    print(f"❌ All retries exhausted: {last_err}")
    return {"success": False, "error": last_err}


def _load_xhs_client():
    """Create an XhsClient using cookies from the MCP server's session."""
    try:
        from xhs import XhsClient
        from xhs.help import sign as xhs_sign
    except ImportError:
        print("❌ xhs library not installed. Run: pip install xhs")
        sys.exit(1)

    cookies_file = COOKIES_PATH
    if not os.path.isfile(cookies_file):
        print(f"❌ Cookies file not found: {cookies_file}")
        print("   Make sure the MCP server has logged in at least once.")
        sys.exit(1)

    with open(cookies_file, "r") as f:
        raw_cookies = json.load(f)

    cookie_str = "; ".join(
        f"{c['name']}={c['value']}"
        for c in raw_cookies
        if c.get("domain", "").endswith("xiaohongshu.com")
    )

    def _sign(url, data=None, a1="", web_session=""):
        return xhs_sign(url, data, a1=a1)

    return XhsClient(cookie=cookie_str, sign=_sign)


def reply_comment_direct(note_id, target_comment_id, content):
    """Reply to a comment using Xiaohongshu's web API directly.

    Bypasses the MCP server's DOM automation, which has known issues
    with locating comments in headless/xvfb environments.
    """
    client = _load_xhs_client()

    try:
        result = client.comment_user(note_id, target_comment_id, content)
        comment = result.get("comment", {})
        print(f"✅ Reply posted (nested) to comment {target_comment_id}: {content}")
        if comment.get("id"):
            print(f"   Comment ID: {comment['id']}")
        return {"success": True, "data": result}
    except Exception as e:
        error_msg = str(e)
        print(f"❌ Direct API reply failed: {error_msg}")
        return {"success": False, "error": error_msg}


def like_note_direct(note_id):
    """Like a note using Xiaohongshu's web API directly."""
    client = _load_xhs_client()
    try:
        result = client.like_note(note_id)
        print(f"✅ Liked note: {note_id}")
        return {"success": True, "data": result}
    except Exception as e:
        print(f"❌ Like failed: {e}")
        return {"success": False, "error": str(e)}


def collect_note_direct(note_id):
    """Collect (favorite) a note using Xiaohongshu's web API directly."""
    client = _load_xhs_client()
    try:
        result = client.collect_note(note_id)
        print(f"✅ Collected note: {note_id}")
        return {"success": True, "data": result}
    except Exception as e:
        print(f"❌ Collect failed: {e}")
        return {"success": False, "error": str(e)}


def get_user_profile(user_id, xsec_token):
    """Get a user's profile page."""
    try:
        payload = {
            "user_id": user_id,
            "xsec_token": xsec_token
        }
        resp = requests.post(
            f"{BASE_URL}/api/v1/user/profile",
            json=payload,
            timeout=TIMEOUT
        )
        data = resp.json()

        if data.get("success"):
            profile = data.get("data", {})
            user_info = profile.get("user", profile)

            print(f"👤 User Profile:\n")
            print(f"Nickname: {user_info.get('nickname', 'Unknown')}")
            print(f"Bio: {user_info.get('desc', user_info.get('bio', 'N/A'))}")
            print(f"Followers: {user_info.get('fans', user_info.get('fansCount', 'N/A'))}")
            print(f"Following: {user_info.get('follows', user_info.get('followCount', 'N/A'))}")
            print(f"Likes received: {user_info.get('liked', user_info.get('likedCount', 'N/A'))}")

            notes = profile.get("notes", [])
            if notes:
                print(f"\n📝 Notes ({len(notes)}):")
                for i, note in enumerate(notes[:10], 1):
                    print(f"  [{i}] {note.get('displayTitle', note.get('title', 'No title'))}")
        else:
            print(f"❌ Failed to get profile: {data.get('error', 'Unknown error')}")

        return data
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP server.")
        sys.exit(1)


def _compress_image(src_path, dst_path, quality=85, max_width=1080):
    """Compress a single image to JPEG. Returns dst_path."""
    try:
        from PIL import Image
    except ImportError:
        print("⚠️  Pillow not installed, skipping compression. Run: pip install Pillow")
        return src_path

    img = Image.open(src_path).convert("RGB")
    w, h = img.size
    if w > max_width:
        ratio = max_width / w
        img = img.resize((max_width, int(h * ratio)), Image.LANCZOS)
    img.save(dst_path, "JPEG", quality=quality, optimize=True)
    return dst_path


def _auto_compress_images(images, quality=85, max_width=1080):
    """Check image sizes; compress any that exceed MAX_IMAGE_SIZE_KB.
    Returns a list of (possibly compressed) image paths."""
    result = []
    tmp_dir = None

    for img_path in images:
        if not os.path.isfile(img_path):
            result.append(img_path)
            continue

        size_kb = os.path.getsize(img_path) / 1024
        if size_kb <= MAX_IMAGE_SIZE_KB:
            result.append(img_path)
            continue

        if tmp_dir is None:
            tmp_dir = tempfile.mkdtemp(prefix="xhs_compressed_")
            print(f"📦 Auto-compressing large images (>{MAX_IMAGE_SIZE_KB}KB) -> {tmp_dir}")

        name = os.path.splitext(os.path.basename(img_path))[0] + ".jpg"
        dst = os.path.join(tmp_dir, name)
        _compress_image(img_path, dst, quality, max_width)
        dst_kb = os.path.getsize(dst) / 1024
        print(f"   {os.path.basename(img_path)}: {size_kb:.0f}KB -> {dst_kb:.0f}KB")
        result.append(dst)

    return result


def publish_note(title, content, images, tags=None, upload_wait=0, no_compress=False):
    """Publish a new note with optional auto-compression and post-upload wait."""
    try:
        image_list = images if isinstance(images, list) else [images]

        if not no_compress:
            image_list = _auto_compress_images(image_list)

        if upload_wait > 0:
            print(f"⏳ Waiting {upload_wait}s before publish (--upload-wait)...")
            time.sleep(upload_wait)

        payload = {
            "title": title,
            "content": content,
            "images": image_list
        }
        if tags:
            payload["tags"] = tags if isinstance(tags, list) else [tags]

        print(f"🚀 Publishing: {len(image_list)} images, {len(tags or [])} tags...")
        resp = requests.post(
            f"{BASE_URL}/api/v1/publish",
            json=payload,
            timeout=180
        )
        data = resp.json()

        if data.get("success"):
            print(f"✅ Note published successfully!")
            print(f"   Post ID: {data.get('data', {}).get('post_id', 'Unknown')}")
        else:
            print(f"❌ Publish failed: {data.get('error', 'Unknown error')}")

        return data
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to MCP server.")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Xiaohongshu MCP Client",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # status command
    subparsers.add_parser("status", help="Check login status")
    
    # search command
    search_parser = subparsers.add_parser("search", help="Search notes")
    search_parser.add_argument("keyword", help="Search keyword")
    search_parser.add_argument("--sort", default="综合", 
                               choices=["综合", "最新", "最多点赞", "最多评论", "最多收藏"],
                               help="Sort by")
    search_parser.add_argument("--type", default="不限",
                               choices=["不限", "视频", "图文"],
                               help="Note type")
    search_parser.add_argument("--time", default="不限",
                               choices=["不限", "一天内", "一周内", "半年内"],
                               help="Publish time")
    search_parser.add_argument("--json", action="store_true", help="Output raw JSON")
    
    # detail command
    detail_parser = subparsers.add_parser("detail", help="Get note details")
    detail_parser.add_argument("feed_id", help="Feed ID")
    detail_parser.add_argument("xsec_token", help="Security token")
    detail_parser.add_argument("--comments", action="store_true", help="Load all comments")
    detail_parser.add_argument("--json", action="store_true", help="Output raw JSON")
    
    # feeds command
    feeds_parser = subparsers.add_parser("feeds", help="Get recommended feeds")
    feeds_parser.add_argument("--json", action="store_true", help="Output raw JSON")
    
    # publish command
    publish_parser = subparsers.add_parser("publish", help="Publish a note")
    publish_parser.add_argument("title", help="Note title")
    publish_parser.add_argument("content", help="Note content")
    publish_parser.add_argument("images", help="Image paths (comma-separated)")
    publish_parser.add_argument("--tags", help="Tags (comma-separated)")
    publish_parser.add_argument("--upload-wait", type=int, default=0,
                                help="Extra seconds to wait before publish (default: 0)")
    publish_parser.add_argument("--no-compress", action="store_true",
                                help="Skip auto-compression of large images")

    # comment command
    comment_parser = subparsers.add_parser("comment", help="Post a comment to a note")
    comment_parser.add_argument("feed_id", help="Feed ID")
    comment_parser.add_argument("xsec_token", help="Security token")
    comment_parser.add_argument("content", help="Comment content")
    comment_parser.add_argument("--retries", type=int, default=DEFAULT_RETRIES,
                                help=f"Max retries on anti-bot block (default: {DEFAULT_RETRIES})")

    # reply command
    reply_parser = subparsers.add_parser("reply", help="Reply to a comment")
    reply_parser.add_argument("feed_id", help="Feed ID")
    reply_parser.add_argument("xsec_token", help="Security token")
    reply_parser.add_argument("content", help="Reply content")
    reply_parser.add_argument("--comment-id", help="Target comment ID (at least one of --comment-id or --user-id required)")
    reply_parser.add_argument("--user-id", help="Target user ID (at least one of --comment-id or --user-id required)")
    reply_parser.add_argument("--retries", type=int, default=DEFAULT_RETRIES,
                                help=f"Max retries on anti-bot block (default: {DEFAULT_RETRIES})")

    # profile command
    profile_parser = subparsers.add_parser("profile", help="Get user profile")
    profile_parser.add_argument("user_id", help="User ID")
    profile_parser.add_argument("xsec_token", help="Security token")
    profile_parser.add_argument("--json", action="store_true", help="Output raw JSON")

    # like command (direct API)
    like_parser = subparsers.add_parser("like", help="Like a note (direct XHS API)")
    like_parser.add_argument("note_id", help="Note ID")

    # collect command (direct API)
    collect_parser = subparsers.add_parser("collect", help="Collect/favorite a note (direct XHS API)")
    collect_parser.add_argument("note_id", help="Note ID")

    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    if args.command == "status":
        result = check_status()
    elif args.command == "search":
        result = search_notes(args.keyword, args.sort, args.type, args.time)
        if hasattr(args, 'json') and args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "detail":
        result = get_note_detail(args.feed_id, args.xsec_token, args.comments)
        if hasattr(args, 'json') and args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "feeds":
        result = get_feeds()
        if hasattr(args, 'json') and args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "publish":
        images = args.images.split(",")
        tags = args.tags.split(",") if args.tags else None
        result = publish_note(args.title, args.content, images, tags,
                              upload_wait=args.upload_wait,
                              no_compress=args.no_compress)
    elif args.command == "comment":
        result = post_comment(args.feed_id, args.xsec_token, args.content,
                              retries=args.retries)
    elif args.command == "reply":
        result = reply_comment(args.feed_id, args.xsec_token, args.content,
                               comment_id=args.comment_id, user_id=args.user_id,
                               retries=args.retries)
    elif args.command == "profile":
        result = get_user_profile(args.user_id, args.xsec_token)
        if hasattr(args, 'json') and args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    elif args.command == "like":
        result = like_note_direct(args.note_id)
    elif args.command == "collect":
        result = collect_note_direct(args.note_id)


if __name__ == "__main__":
    main()
