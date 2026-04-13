"""
organize_photos.py — Digital Alchemy Academy
=============================================
Reads every photo in your folder using Gemini Vision AI,
classifies it into a category, and MOVES it into the right subfolder.

BEFORE RUNNING:
  1. pip install -r requirements.txt
  2. Set your Gemini API key:
       Windows:  set GEMINI_API_KEY=your_key_here
       Mac/Linux: export GEMINI_API_KEY=your_key_here
  3. Update PHOTOS_DIR below to point to your photos folder
  4. Edit CATEGORIES to match YOUR content (see the TODO below)
  5. Run: python organize_photos.py

Resumable: if it stops, just run it again — it picks up where it left off.
"""

import os
import sys
import json
import time
import shutil
from pathlib import Path
from io import BytesIO

from google import genai
from google.genai import types
from PIL import Image

# ── CONFIG — Edit these to match your setup ───────────────────────────────────

# Folder containing your photos (use forward slashes or raw string)
PHOTOS_DIR = Path(r"C:\YOUR\PHOTOS\FOLDER\HERE")

# Where organized photos will go (created automatically)
ORGANIZED_DIR = PHOTOS_DIR / "Organized"

# Progress file — keeps track of what's been processed so you can resume
PROGRESS_FILE = PHOTOS_DIR / "organize_progress.json"

# ── TODO: Define YOUR categories below ────────────────────────────────────────
# These are the folders Gemini will sort your photos into.
# Add, remove, or rename to match what's actually in your photos.
# Rule of thumb: 10-20 categories works best. Too few = everything in "Other".
#
# Each entry is: "Category Name": "description of what belongs here"
#
# Example for a food blogger:
#   "Recipes": "screenshots of recipes, ingredients, cooking instructions",
#   "Restaurant Reviews": "photos of restaurant menus, food plates, yelp reviews",

CATEGORIES = {
    # ↓↓↓ Replace these with YOUR categories ↓↓↓
    "Facebook":          "Facebook posts, stories, groups, comments, marketplace",
    "Instagram":         "Instagram posts, reels, stories, DMs, explore page",
    "Twitter & X":       "Tweets, X posts, threads, replies",
    "TikTok":            "TikTok videos, comments, For You page, profiles",
    "YouTube":           "YouTube videos, comments, channels, playlists",
    "Snapchat":          "Snapchat snaps, stories, chats",
    "Reddit":            "Reddit posts, comments, subreddits",
    "Messages & Texts":  "iMessage, SMS, WhatsApp, group chats",
    "ChatGPT & AI":      "ChatGPT, Claude, Gemini, or other AI tool conversations",
    "Receipts":          "Order confirmations, receipts, shopping apps",
    "Lock Screen":       "iPhone lock screen, home screen, wallpapers, alarms",
    "News & Articles":   "News websites, blog posts, online articles",
    "Other":             "Anything that doesn't fit another category",
    # ↑↑↑ Replace these with YOUR categories ↑↑↑
}

# ── Advanced settings (optional) ──────────────────────────────────────────────
GEMINI_MODEL    = "gemini-3.1-flash-lite-preview"  # fast + free preview tier
MAX_IMAGE_SIZE  = 1024   # resize images to this size before sending (saves cost)
REQUEST_DELAY   = 0.5    # seconds between API calls (increase if rate limited)


# ── Core logic (no need to edit below this line) ──────────────────────────────

CLASSIFICATION_PROMPT = """Look at this screenshot and classify it into EXACTLY ONE category.
Reply with ONLY the category name — nothing else.

Categories:
{categories}

If unsure, pick "Other".
"""


def load_progress():
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {"processed": {}, "errors": []}


def save_progress(progress):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f, indent=2)


def resize_image(img_path):
    img = Image.open(img_path)
    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")
    w, h = img.size
    longest = max(w, h)
    if longest > MAX_IMAGE_SIZE:
        scale = MAX_IMAGE_SIZE / longest
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    return img


def image_to_bytes(img):
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def unique_dest(folder, filename):
    dest = folder / filename
    if not dest.exists():
        return dest
    stem, suffix = Path(filename).stem, Path(filename).suffix
    counter = 2
    while dest.exists():
        dest = folder / f"{stem}_{counter}{suffix}"
        counter += 1
    return dest


def classify(client, img_path):
    cat_list = "\n".join(f"- {name}: {desc}" for name, desc in CATEGORIES.items())
    prompt = CLASSIFICATION_PROMPT.format(categories=cat_list)
    try:
        img = resize_image(img_path)
        img_bytes = image_to_bytes(img)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                prompt,
            ],
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_budget=0)
            ),
        )
        result = response.text.strip().strip('"').strip("'")
        # Exact match first
        for cat in CATEGORIES:
            if cat.lower() == result.lower():
                return cat
        # Partial match fallback
        for cat in CATEGORIES:
            if cat.lower() in result.lower() or result.lower() in cat.lower():
                return cat
        return "Other"
    except Exception as e:
        print(f"    ! API error: {e}")
        return None


def collect_images():
    images = []
    for f in PHOTOS_DIR.rglob("*"):
        if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg"):
            # Skip anything already in Organized/
            if "Organized" not in str(f):
                images.append(f)
    return sorted(images)


def main():
    # Validate setup
    if not PHOTOS_DIR.exists() or str(PHOTOS_DIR) == str(Path(r"C:\YOUR\PHOTOS\FOLDER\HERE")):
        print("ERROR: Update PHOTOS_DIR at the top of this file to point to your photos.")
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY") or (sys.argv[1] if len(sys.argv) > 1 else None)
    if not api_key:
        print("ERROR: Set your GEMINI_API_KEY environment variable first.")
        print("  Windows:  set GEMINI_API_KEY=your_key_here")
        print("  Mac/Linux: export GEMINI_API_KEY=your_key_here")
        sys.exit(1)

    client = genai.Client(api_key=api_key)

    print("Scanning for images...")
    all_images = collect_images()
    print(f"Found {len(all_images)} images.")

    progress = load_progress()
    already_done = set(progress["processed"].keys())
    to_process = [p for p in all_images if str(p) not in already_done]

    print(f"Already processed: {len(already_done)}")
    print(f"Remaining: {len(to_process)}\n")

    if not to_process:
        print("All done! Run generate_report.py to see your report.")
        return

    for i, img_path in enumerate(to_process, start=1):
        print(f"[{i}/{len(to_process)}] {img_path.name} ...", end=" ", flush=True)

        category = classify(client, img_path)
        if category is None:
            time.sleep(2)
            category = classify(client, img_path)
        if category is None:
            category = "Other"
            progress["errors"].append(str(img_path))

        dest_folder = ORGANIZED_DIR / category
        dest_folder.mkdir(parents=True, exist_ok=True)
        dest_path = unique_dest(dest_folder, img_path.name)
        shutil.move(str(img_path), str(dest_path))

        progress["processed"][str(img_path)] = category
        save_progress(progress)

        safe = category.encode("ascii", errors="replace").decode()
        print(f"-> {safe}")
        time.sleep(REQUEST_DELAY)

    # Summary
    counts = {}
    for v in progress["processed"].values():
        counts[v] = counts.get(v, 0) + 1

    print("\n" + "=" * 50)
    print("DONE! Here's your breakdown:")
    for cat in sorted(counts, key=counts.get, reverse=True):
        print(f"  {cat:<30} {counts[cat]:>5}")
    print("=" * 50)
    print("\nNext step: run subcategorize_photos.py for deeper sorting")
    print("Or run generate_report.py to get your HTML report now")


if __name__ == "__main__":
    main()
