# Photo Organizer — Claude Code Instructions

## What This Project Does
This tool takes a folder of iPhone screenshots and organizes them into
categories using the Gemini Vision API. It reads the text and content
on each photo and sorts it automatically.

## Student Setup Checklist
Before running anything, make sure:
1. Python 3.10+ is installed (`python --version`)
2. A Gemini API key is ready (free at https://aistudio.google.com)
3. Their photo folder path is known

## The 3 Scripts (run in order)

### Step 1 — organize_photos.py
Sorts photos into 18 top-level categories (Facebook, Instagram, etc.)
- Run: `python organize_photos.py`
- Input: folder of photos
- Output: `Organized/` folder with 18 subfolders
- Saves progress to `organize_progress.json` (resumable)

### Step 2 — subcategorize_photos.py
Deep-dives each category into sub-topics with 1-sentence descriptions
- Run: `python subcategorize_photos.py`
- Input: `Organized/` folder + `organize_progress.json`
- Output: sub-folders inside each category
- Saves progress to `subcategorize_progress.json` (resumable)

### Step 3 — generate_report.py
Builds a branded HTML intelligence report from all the data
- Run: `python generate_report.py`
- Input: `subcategorize_progress.json`
- Output: `PHOTO_REPORT.html` (open in browser)

## How to Help Students

When a student says "set up the project":
1. Run `pip install -r requirements.txt`
2. Ask them for their Gemini API key
3. Ask them for the path to their photos folder
4. Update the BASE_DIR and ORGANIZED_DIR paths in organize_photos.py

When a student says "run it" or "start organizing":
1. Confirm setup is complete
2. Set GEMINI_API_KEY in environment
3. Run organize_photos.py first
4. When done, run subcategorize_photos.py
5. When done, run generate_report.py
6. Open PHOTO_REPORT.html

When a student hits an error:
- UnicodeEncodeError → already fixed with ascii encode
- FileNotFoundError → photo was already moved, script skips it
- API 404 error → wrong model name, check available models
- EOFError on input() → script launched without API key set
- Rate limit error → increase REQUEST_DELAY from 0.5 to 1.0

## Customizing Categories
Students can edit the CATEGORIES list in organize_photos.py and
the SUBCATEGORIES dict in subcategorize_photos.py to fit their own
photo collection. The AI adapts automatically.

## Cost
- Uses Gemini 3.1 Flash Lite (preview = free tier)
- Paid fallback: ~$0.50 per 5,000 photos
- No Anthropic/OpenAI key needed
