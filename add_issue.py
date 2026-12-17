#!/usr/bin/env python3
"""
Add a new GSS newsletter issue to data.json, semi-automatically.

Usage:
  python3 add_issue.py issues/january-2027-issue-1-5.pdf
  # Issue number and title are auto-detected from the PDF.
  # You can still override: --issue 1.5 --title "January 2027"

What it does:
  1. Extracts text from the PDF with pdftotext (poppler, usually installed).
  2. Makes a cover thumbnail from page 1 with pdftoppm, saved to assets/cover-<issue>.webp.
  3. Adds a draft entry to data.json with the full extracted text.
     It tries to split articles on lines starting with "by ".
     Titles/authors are detected automatically. A quick glance at data.json is still wise,
     but the site works even without it.
     After that, the search box, author/issue/month filters and the
     latest-4 grid update automatically, because they are all built
     from data.json. No other file needs editing.

Requires: pdftotext, pdftoppm (poppler-utils). On Ubuntu: sudo apt install poppler-utils
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAILED:", " ".join(cmd), r.stderr[:500], file=sys.stderr)
        sys.exit(1)
    return r.stdout

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", nargs="?", default="")
    ap.add_argument("--scan", action="store_true", help="Scan issues/*.pdf and add any issue not yet in data.json (used by GitHub Actions)")
    ap.add_argument("--issue", default="", help="e.g. 1.5 — auto-detected from the PDF if omitted")
    ap.add_argument("--title", default="", help="e.g. January 2027 — auto-detected from the PDF if omitted")
    ap.add_argument("--date", default="", help="YYYY-MM, e.g. 2027-01. Defaults from title if it contains a month/year.")
    args = ap.parse_args()

    if args.scan:
        import json as _json
        base_dir = Path(__file__).parent
        data = _json.loads((base_dir / "data.json").read_text())
        known_pdfs = {i.get("pdf", "") for i in data["issues"]}
        added = 0
        for pdf_file in sorted((base_dir / "issues").glob("*.pdf")):
            rel = f"issues/{pdf_file.name}"
            if rel in known_pdfs:
                print(f"Skip already known: {rel}")
                continue
            print(f"New PDF found: {rel}")
            r = subprocess.run([sys.executable, str(Path(__file__)), rel], cwd=str(base_dir))
            if r.returncode == 0:
                added += 1
            else:
                print(f"Could not add {rel} (maybe issue already exists), skipping")
        print(f"Scan done. Added {added} new issue(s).")
        return
    if not args.pdf:
        ap.error("pdf is required unless --scan is used")

    pdf = Path(args.pdf)
    if not pdf.exists():
        print(f"PDF not found: {pdf}", file=sys.stderr); sys.exit(1)

    base = Path(__file__).parent
    data_path = base / "data.json"
    data = json.loads(data_path.read_text())

    text = run(["pdftotext", "-layout", str(pdf), "-"])
    text = re.sub(r"\n{3,}", "\n\n", text).strip()

    # Auto-detect issue number and title from the PDF itself, e.g. "Issue 1.5" + "January 2027"
    if not args.issue:
        m = re.search(r"Issue\s+(\d+\.\d+)", text)
        args.issue = m.group(1) if m else ""
        if not args.issue:
            print("Could not detect issue number from PDF. Pass --issue 1.5", file=sys.stderr); sys.exit(1)
    if not args.title:
        m = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})", text)
        args.title = f"{m.group(1)} {m.group(2)}" if m else f"Issue {args.issue}"
    print(f"Auto-detected: Issue {args.issue} — {args.title}")
    if any(i["id"] == args.issue for i in data["issues"]):
        print(f"Issue {args.issue} already exists in data.json", file=sys.stderr); sys.exit(1)

    # Date guess
    date = args.date
    if not date:
        m = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})", args.title)
        months = {"January":"01","February":"02","March":"03","April":"04","May":"05","June":"06","July":"07","August":"08","September":"09","October":"10","November":"11","December":"12"}
        if m:
            date = f"{m.group(2)}-{months[m.group(1)]}"
            month_name = m.group(1)
            year = int(m.group(2))
        else:
            date = ""
            month_name = ""
            year = 0
    else:
        y, mo = date.split("-")
        year = int(y)
        month_name = ["January","February","March","April","May","June","July","August","September","October","November","December"][int(mo)-1]

    # Cover from page 1
    cover_name = f"cover-{args.issue.replace('.', '-')}.webp"
    cover_path = base / "assets" / cover_name
    tmp = base / "assets" / f"_cover-{args.issue}"
    run(["pdftoppm", "-png", "-f", "1", "-l", "1", "-r", "150", str(pdf), str(tmp)])
    png = Path(str(tmp) + "-1.png")
    try:
        from PIL import Image
        im = Image.open(png)
        im.thumbnail((600, 800))
        im.save(cover_path, "WEBP", quality=85)
        png.unlink()
    except ImportError:
        png.rename(cover_path.with_suffix(".png"))
        cover_name = cover_path.with_suffix(".png").name

    # Draft articles: split on "by <Name>" lines, a common pattern in this newsletter.
    # This is a draft only. Check titles/authors/keywords by hand.
    parts = re.split(r"\nby\s+([A-Z][A-Za-z .'-]+)\n", "\n" + text + "\n")
    articles = []
    if len(parts) >= 3:
        for i in range(1, len(parts), 2):
            author = parts[i].strip()
            body = parts[i+1].strip() if i+1 < len(parts) else ""
            lines = [l.strip() for l in body.splitlines() if l.strip()]
            title = lines[0] if lines else "Untitled article — PLEASE FIX"
            body_text = "\n".join(lines[1:])[:4000] if len(lines) > 1 else body[:4000]
            words = re.findall(r"[A-Za-z]{4,}", body_text.lower())
            from collections import Counter
            stop = set("this that with from have been will about their which after their".split())
            keywords = [w for w, _ in Counter(w for w in words if w not in stop).most_common(6)]
            thumb = ""  # no fake generic image; add the real article image by hand if there is one
            clean = " ".join(body_text.split())
            summary = clean[:200].rsplit(" ", 1)[0] + "..." if len(clean) > 200 else clean
            articles.append({"title": title, "author": author, "keywords": keywords, "summary": summary, "text": body_text, "thumb": thumb})
    if not articles:
        # Fallback: PDF columns mix together, so a clean split is unreliable.
        # Keep the whole text searchable, and pull out author names + frequent words as keywords.
        authors_found = []
        for m in re.finditer(r"by\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})", text):
            name = m.group(1).strip()
            if name not in authors_found and name not in ("GSS Science",):
                authors_found.append(name)
        words = re.findall(r"[A-Za-z]{5,}", text.lower())
        from collections import Counter
        stop = set("about after again being could first great other should through under until while would years".split())
        top = [w for w, _ in Counter(w for w in words if w not in stop).most_common(8)]
        articles = [{"title": "Full issue text — PLEASE SPLIT INTO ARTICLES", "author": "GSS Science & Math News", "keywords": authors_found + top, "summary": "Draft from PDF text. Split into articles in data.json. Detected authors: " + ", ".join(authors_found), "text": text[:8000], "thumb": ""}]
        print("Detected authors:", ", ".join(authors_found) or "(none)")

    entry = {
        "id": args.issue, "issueNumber": args.issue, "title": args.title,
        "year": year, "month": month_name, "date": date,
        "pdf": str(pdf).replace(str(base) + "/", ""),
        "cover": f"assets/{cover_name}",
        "articles": articles,
    }
    data["issues"].append(entry)
    data["issues"].sort(key=lambda x: x.get("date", ""), reverse=True)
    data_path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    print(f"Added draft issue {args.issue} — {args.title}")
    print(f"Cover: assets/{cover_name}")
    print(f"Articles detected: {len(articles)}")
    for a in articles:
        print(f"  - {a['title'][:80]}  by {a['author']}")
    print("Done. A quick glance at data.json is wise, but the site works as-is.")

if __name__ == "__main__":
    main()
