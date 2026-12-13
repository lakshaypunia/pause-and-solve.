"""Regenerate catalog/videos.csv from catalog/videos.json (the JSON is the source of truth)."""
import csv, json, os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = json.load(open(f"{REPO}/catalog/videos.json"))
with open(f"{REPO}/catalog/videos.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["n", "id", "name", "series", "format", "generator", "file", "youtube_title", "youtube_description", "youtube_tags",
                "pinned_comment", "instagram_caption", "answer", "notes", "status_instagram", "status_youtube"])
    for r in rows:
        w.writerow([r["n"], r["id"], r["name"], r["series"], r["format"], r["generator"], r["file"], r["youtube"]["title"],
                    r["youtube"]["description"], ", ".join(r["youtube"]["tags"]), r["youtube"]["pinned_comment"],
                    r["instagram"]["caption"], r.get("answer") or "", r.get("notes") or "",
                    r["status"]["instagram"], r["status"]["youtube"]])
print(len(rows), "rows -> catalog/videos.csv")
