#!/usr/bin/env python3
"""Extract public portfolio sections from the resume PDF."""
import json, re
from datetime import datetime, timezone
from pathlib import Path
import fitz

PDF = Path("resume/Mohit_Resume.pdf")
OUT = Path("data/resume.json")
if not PDF.exists():
    raise SystemExit(f"Resume not found: {PDF}")

doc = fitz.open(PDF)
raw = "\n".join(page.get_text("text") for page in doc)
text = re.sub(r"[ \t]+", " ", raw)
text = re.sub(r"\n{3,}", "\n\n", text).strip()

headings = {
    "summary": r"PROFESSIONAL SUMMARY",
    "competencies": r"(?:CORE COMPETENCIES|CORE SKILLS|SKILLS)",
    "experience": r"(?:PROFESSIONAL EXPERIENCE|WORK EXPERIENCE|EXPERIENCE)",
    "projects": r"(?:DATA ANALYTICS PROJECTS|FEATURED ANALYTICS PROJECTS|PROJECTS)",
    "certifications": r"CERTIFICATIONS(?: & PROJECTS)?",
    "education": r"EDUCATION",
}
matches = []
for key, pattern in headings.items():
    m = re.search(r"(?im)^\s*" + pattern + r"\s*$", text)
    if m:
        matches.append((m.start(), m.end(), key))
matches.sort()
sections = {}
for i, (start, end, key) in enumerate(matches):
    stop = matches[i + 1][0] if i + 1 < len(matches) else len(text)
    sections[key] = text[end:stop].strip()

if not sections.get("summary"):
    raise SystemExit("Could not identify the Professional Summary section; refusing to publish incomplete data.")

payload = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "resume_url": "resume/Mohit_Resume.pdf",
    "summary": sections.get("summary", ""),
    "sections": sections,
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Extracted {len(sections)} resume sections into {OUT}")
