# AI Photo Organizer
### Digital Alchemy Academy — by Desi Baker

> Sort thousands of iPhone screenshots in hours using Gemini AI Vision.
> Built live in Claude Code. Free to run.

---

## What It Does

Drop in a folder of photos → AI reads the text on each one → moves them into organized folders → generates a full intelligence report about your digital life.

**Works best on:** iPhone screenshots, downloads folder, social media saves

---

## Quick Start (5 steps)

### 1. Get the files
Download this repo or copy the scripts to a new folder on your computer.

### 2. Get a free Gemini API key
Go to https://aistudio.google.com → Sign in → Get API key → Copy it

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Open the folder in Claude Code
```bash
cd photo-organizer-da
claude
```
Then just tell Claude: **"Help me set up and run this photo organizer"**

Claude will read the CLAUDE.md file automatically and walk you through the rest.

### 5. Or run manually
```bash
# Windows
set GEMINI_API_KEY=your_key_here
python organize_photos.py

# Mac / Linux
export GEMINI_API_KEY=your_key_here
python organize_photos.py
```

---

## The 3 Scripts

| Script | What it does | Time |
|---|---|---|
| `organize_photos.py` | Sorts photos into your categories | ~45 min / 5k photos |
| `subcategorize_photos.py` | Deep sorts into sub-topics + writes descriptions | ~3 hrs / 5k photos |
| `generate_report.py` | Builds a branded HTML report | Instant |

Run them in order. Each one picks up where the last left off.

---

## Customizing Your Categories

Open `organize_photos.py` and find the `CATEGORIES` section:

```python
CATEGORIES = {
    "Facebook":   "Facebook posts, stories, groups",
    "Instagram":  "Instagram posts, reels, stories",
    # Add your own here...
}
```

Change these to match YOUR photo collection. Running a business?
Try categories like `Client Work`, `Invoices`, `Inspiration`, `Contracts`.

---

## Cost

The script uses **Gemini 3.1 Flash Lite Preview** — currently free.

If it switches to paid pricing:
- ~$0.10 per 1,000 photos
- 5,000 photos ≈ $0.50 total

---

## Troubleshooting

**"Update PHOTOS_DIR" error** → Edit the path at the top of `organize_photos.py`

**API key error** → Make sure you ran `set GEMINI_API_KEY=...` first

**Script stopped mid-run** → Just run it again. It resumes automatically.

**Wrong categories** → Edit `CATEGORIES` and delete `organize_progress.json` to re-run

**Rate limit errors** → Change `REQUEST_DELAY = 0.5` to `REQUEST_DELAY = 2`

---

## Using With Claude Code

This repo has a `CLAUDE.md` file that tells Claude exactly how to help you.
When you open this folder in Claude Code, just say things like:

- *"Help me get set up"*
- *"My script crashed, what happened?"*
- *"Add a category for workout videos"*
- *"The API key isn't working"*

Claude reads the project context automatically and knows what to do.

---

## What You'll Learn

By building / running this project you'll understand:
- How to use AI Vision APIs (Gemini)
- How to process images in Python with Pillow
- How to build resumable scripts with progress tracking
- How CLAUDE.md makes any project self-documenting
- How to generate reports from structured JSON data

---

Built by **Desi Baker** — Digital Alchemy Academy
[beacons.ai/dbcreations](https://beacons.ai/dbcreations) | [digitalalchemy.dev](https://digitalalchemy.dev)
