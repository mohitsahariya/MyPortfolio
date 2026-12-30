#!/usr/bin/env python3
"""Extract and validate public portfolio sections from the current resume PDF."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import fitz

PDF = Path("resume/Mohit_Resume.pdf")
OUT = Path("data/resume.json")
REQUIRED = ("summary", "experience")

if not PDF.is_file() or PDF.stat().st_size < 10_000:
    raise SystemExit(f"Resume PDF is missing or unexpectedly small: {PDF}")

try:
    with fitz.open(PDF) as doc:
        if doc.page_count < 1:
            raise SystemExit("Resume PDF has no pages.")
        raw = "\n".join(page.get_text("text") for page in doc)
except Exception as exc:
    raise SystemExit(f"Could not read resume PDF: {exc}")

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
    match = re.search(r"(?im)^\s*" + pattern + r"\s*$", text)
    if match:
        matches.append((match.start(), match.end(), key))
matches.sort()

sections = {}
for index, (start, end, key) in enumerate(matches):
    stop = matches[index + 1][0] if index + 1 < len(matches) else len(text)
    section = text[end:stop].strip()
    if section:
        sections[key] = section

for key in REQUIRED:
    if len(sections.get(key, "")) < 100:
        raise SystemExit(
            f"Required resume section '{key}' is missing or too short; "
            "the existing portfolio data will not be overwritten."
        )

if len(sections) < 4:
    raise SystemExit(
        f"Only {len(sections)} resume sections were detected; "
        "refusing to publish incomplete portfolio data."
    )

payload = {
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "resume_url": "resume/Mohit_Resume.pdf",
    "summary": sections["summary"],
    "sections": sections,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
temporary = OUT.with_suffix(".json.tmp")
temporary.write_text(
    json.dumps(payload, ensure_ascii=False, indent=2),
    encoding="utf-8",
)
temporary.replace(OUT)
print(f"Validated and extracted {len(sections)} resume sections into {OUT}")
