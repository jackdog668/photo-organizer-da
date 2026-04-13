"""
subcategorize_photos.py
-----------------------
Second-pass Gemini scan: reads each organized photo, assigns a sub-category,
and writes a 1-sentence description. Physically moves files into sub-folders.

Resumable via subcategorize_progress.json.

Usage:
    set GEMINI_API_KEY=your_key_here
    python subcategorize_photos.py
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

# ── Config ────────────────────────────────────────────────────────────────────

# Update this to match your photos folder (same as in organize_photos.py)
BASE_DIR = Path(r"C:\YOUR\PHOTOS\FOLDER\HERE")
ORGANIZED_DIR = BASE_DIR / "Organized"
PROGRESS_FILE = BASE_DIR / "subcategorize_progress.json"
SOURCE_PROGRESS = BASE_DIR / "organize_progress.json"

MAX_IMAGE_SIZE = 1024
REQUEST_DELAY = 0.5

# Sub-categories per top-level category
SUBCATEGORIES = {
    "Facebook": [
        "Sports/NFL", "AI-Generated Content", "Memes/Humor", "News/Politics",
        "Groups/Community", "Business/Marketing", "Personal/Friends", "Viral Posts", "Other"
    ],
    "Twitter & X": [
        "Sports", "AI/Tech", "Politics/News", "Humor/Memes",
        "Business/Hustle", "Motivation", "Personal", "Viral/Trending", "Other"
    ],
    "ChatGPT & AI Tools": [
        "Prompts/Outputs", "AI Art", "Research/Learning", "Coding Help",
        "Business Ideas", "Tools/Comparisons", "Other"
    ],
    "Instagram": [
        "Fitness/Lifestyle", "Fashion/Style", "Food", "Business/Entrepreneur",
        "Motivation", "People/Influencers", "Memes", "Other"
    ],
    "TikTok": [
        "Comedy/Entertainment", "Business/Money", "AI/Tech", "Sports", "Lifestyle", "Other"
    ],
    "Dating Apps": [
        "Matches/Profiles", "Conversations/DMs", "Bios", "Other"
    ],
    "Receipts & Shopping": [
        "Food/Restaurants", "Clothing/Shoes", "Electronics/Tech", "Subscriptions/Services", "Other"
    ],
    "Lock Screen & Alarms": [
        "Wallpapers/DB Creations", "Alarms", "Notifications", "Other"
    ],
    "YouTube": [
        "AI/Tech", "Business/Finance", "Entertainment", "Sports", "Tutorials", "Other"
    ],
    "Messages & Texts": [
        "Business/Work", "Personal/Friends", "Group Chats", "Automated/Spam", "Other"
    ],
    "BLK Dating App": [
        "Matches", "Conversations", "Profiles", "Other"
    ],
    "News & Articles": [
        "AI/Tech", "Sports", "Finance/Business", "Politics", "Health", "Other"
    ],
    "Reddit": [
        "AI/Tech", "Business", "Sports", "Humor", "Other"
    ],
    "Other": [
        "AI/Tech", "Social Media", "Shopping", "Personal", "Documents/Screenshots", "Random"
    ],
    "Phone & Calls": [
        "Missed Calls", "Voicemail", "Contact Info", "Other"
    ],
    "NSFW & Women Photos": [
        "NSFW & Women Photos"  # no sub-split, map to self
    ],
    "Music & Lyrics": [
        "Hip-Hop/Rap", "R&B", "Other"
    ],
    "Snapchat": [
        "Stories", "Chats", "Other"
    ],
}


# ── Helpers ───────────────────────────────────────────────────────────────────

def load_json(path):
    if Path(path).exists():
        with open(path) as f:
            return json.load(f)
    return {}


def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def resize_image(img_path: Path) -> Image.Image:
    img = Image.open(img_path)
    if img.mode in ("RGBA", "P", "LA"):
        img = img.convert("RGB")
    w, h = img.size
    longest = max(w, h)
    if longest > MAX_IMAGE_SIZE:
        scale = MAX_IMAGE_SIZE / longest
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
    return img


def image_to_bytes(img: Image.Image) -> bytes:
    buf = BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def unique_dest(dest_folder: Path, filename: str) -> Path:
    dest = dest_folder / filename
    if not dest.exists():
        return dest
    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 2
    while dest.exists():
        dest = dest_folder / f"{stem}_{counter}{suffix}"
        counter += 1
    return dest


def classify_sub(client, img_path: Path, category: str) -> dict:
    subcats = SUBCATEGORIES.get(category, ["Other"])

    # Single-item categories (NSFW) — skip API call
    if len(subcats) == 1:
        return {"subcategory": subcats[0], "description": f"{category} photo"}

    subcat_list = "\n".join(f"- {s}" for s in subcats)
    prompt = f"""You are analyzing an iPhone screenshot.
Category: {category}

Pick the best sub-category from this list:
{subcat_list}

Also write ONE sentence describing what is specifically shown in this image (text, people, topic, brand, etc).

Reply in this exact JSON format only, no markdown:
{{"subcategory": "chosen sub-category", "description": "one sentence about the image"}}"""

    try:
        img = resize_image(img_path)
        img_bytes = image_to_bytes(img)
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-preview",
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                prompt,
            ],
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_budget=0)
            ),
        )
        text = response.text.strip()
        # Strip markdown code fences if present
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        result = json.loads(text.strip())
        # Validate subcategory
        if result.get("subcategory") not in subcats:
            result["subcategory"] = "Other"
        return result
    except Exception as e:
        print(f"    ! API error: {e}")
        return None


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key and len(sys.argv) > 1:
        api_key = sys.argv[1]
    if not api_key:
        print("No API key. Set GEMINI_API_KEY or pass as argument.")
        sys.exit(1)

    client = genai.Client(api_key=api_key)

    # Load which files are in which category
    source_progress = load_json(SOURCE_PROGRESS)
    if not source_progress:
        print("organize_progress.json not found. Run organize_photos.py first.")
        sys.exit(1)

    # Load our own progress
    sub_progress = load_json(PROGRESS_FILE)
    if not sub_progress:
        sub_progress = {"processed": {}, "errors": []}

    already_done = set(sub_progress["processed"].keys())

    # Build work list: files currently in Organized/<category>/
    work_list = []
    for orig_path_str, category in source_progress.get("processed", {}).items():
        orig_path = Path(orig_path_str)
        # Current location after first pass
        current_path = ORGANIZED_DIR / category / orig_path.name
        if str(current_path) in already_done:
            continue
        if current_path.exists():
            work_list.append((current_path, category))
        else:
            # May have been renamed for uniqueness — skip for now
            pass

    total = len(work_list)
    print(f"Files to sub-categorize: {total}")
    print(f"Already done: {len(already_done)}\n")

    for i, (img_path, category) in enumerate(work_list, start=1):
        print(f"[{i}/{total}] {img_path.name} ({category}) ...", end=" ", flush=True)

        result = classify_sub(client, img_path, category)

        if result is None:
            time.sleep(2)
            result = classify_sub(client, img_path, category)

        if result is None:
            result = {"subcategory": "Other", "description": "Error processing image"}
            sub_progress["errors"].append(str(img_path))

        subcategory = result["subcategory"]
        description = result.get("description", "")

        dest_folder = ORGANIZED_DIR / category / subcategory
        dest_folder.mkdir(parents=True, exist_ok=True)

        # Re-check file still exists (may have been moved by a prior run)
        if not img_path.exists():
            print(f"    ! File missing, skipping: {img_path.name}")
            sub_progress["processed"][str(img_path)] = {
                "category": category,
                "subcategory": subcategory,
                "description": description,
                "dest": "missing",
            }
            save_json(PROGRESS_FILE, sub_progress)
            continue

        dest_path = unique_dest(dest_folder, img_path.name)
        shutil.move(str(img_path), str(dest_path))

        # Save BEFORE printing so progress is never lost on Unicode crash
        sub_progress["processed"][str(img_path)] = {
            "category": category,
            "subcategory": subcategory,
            "description": description,
            "dest": str(dest_path),
        }
        save_json(PROGRESS_FILE, sub_progress)

        # Strip non-ASCII chars so Windows cp1252 log files don't crash
        safe_desc = description.encode("ascii", errors="replace").decode()
        print(f"-> {subcategory}")
        print(f"   {safe_desc}")

        time.sleep(REQUEST_DELAY)

    # Summary
    print("\n" + "=" * 60)
    print("DONE! Sub-category breakdown:")
    print("=" * 60)
    cat_sub_counts = {}
    for item in sub_progress["processed"].values():
        cat = item["category"]
        sub = item["subcategory"]
        cat_sub_counts.setdefault(cat, {})
        cat_sub_counts[cat][sub] = cat_sub_counts[cat].get(sub, 0) + 1

    for cat in sorted(cat_sub_counts, key=lambda c: sum(cat_sub_counts[c].values()), reverse=True):
        total_cat = sum(cat_sub_counts[cat].values())
        print(f"\n  {cat} ({total_cat})")
        for sub in sorted(cat_sub_counts[cat], key=cat_sub_counts[cat].get, reverse=True):
            print(f"    {sub:<35} {cat_sub_counts[cat][sub]:>4}")

    if sub_progress["errors"]:
        print(f"\nErrors: {len(sub_progress['errors'])}")
    print("=" * 60)
    print("\nNow run: python generate_report.py")


if __name__ == "__main__":
    main()
