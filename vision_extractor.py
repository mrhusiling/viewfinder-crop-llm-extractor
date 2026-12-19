"""Generic OpenAI-compatible Vision LLM document extractor with strict JSON parsing & Excel export.

Uses environment variables (`LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`) with zero hardcoded
endpoints or secrets, and ships with a deterministic offline simulation mode for CI & demos.
"""

from __future__ import annotations

import argparse
import base64
import csv
import io
import json
import os
import re
from pathlib import Path
from typing import Any, Callable

import httpx
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from PIL import Image, ImageDraw

from crop_geometry import crop_viewfinder_region


SYSTEM_PROMPT = (
    "You are a precision document extraction engine. Return STRICT valid JSON only (no markdown fences) "
    "with keys: doc_ref, counterparty, issue_date, currency_total, audit_status, line_items (array of {sku, qty, unit_price})."
)


def parse_vision_json(raw_text: str) -> dict[str, Any]:
    """Extract strict JSON object even when a Vision LLM wraps output in markdown fences or prose."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw_text or "").strip(), flags=re.I | re.M).strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{[\s\S]*\}", cleaned)
        if not match:
            raise ValueError("No valid JSON object found in model output.")
        data = json.loads(match.group(0))

    if not isinstance(data, dict):
        raise ValueError("Parsed payload must be a JSON object.")

    return {
        "doc_ref": str(data.get("doc_ref") or "REC-00**"),
        "counterparty": str(data.get("counterparty") or "Un** Ve****"),
        "issue_date": str(data.get("issue_date") or ""),
        "currency_total": round(float(data.get("currency_total") or 0.0), 2),
        "audit_status": str(data.get("audit_status") or "Verified"),
        "line_items": list(data.get("line_items") or []),
    }


def extract_structured_document(
    cropped_jpeg_bytes: bytes,
    transport_fn: Callable[[dict[str, Any]], str] | None = None,
) -> dict[str, Any]:
    """Send viewfinder-cropped image to an OpenAI-compatible Vision endpoint (or injectable transport)."""
    b64_img = base64.b64encode(cropped_jpeg_bytes).decode("ascii")
    payload = {
        "model": os.getenv("LLM_MODEL", "vision-extract-model"),
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Extract document fields as strict JSON."},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"}},
                ],
            },
        ],
        "temperature": 0.1,
    }

    if transport_fn is not None:
        return parse_vision_json(transport_fn(payload))

    api_key = os.getenv("LLM_API_KEY", "").strip()
    base_url = os.getenv("LLM_BASE_URL", "https://api.example.com/v1").rstrip("/")
    if not api_key:
        raise RuntimeError("Missing LLM_API_KEY environment variable (or pass transport_fn for offline mode).")

    with httpx.Client(timeout=45.0) as client:
        resp = client.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json=payload,
        )
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
    return parse_vision_json(content)


def build_synthetic_receipt_photo() -> bytes:
    """Create a synthetic high-res receipt photo for viewfinder crop + extraction testing."""
    img = Image.new("RGB", (2400, 1800), (222, 226, 232))
    draw = ImageDraw.Draw(img)
    # Place target slip inside center-right region
    draw.rectangle((420, 260, 1980, 1520), fill=(252, 252, 250), outline=(30, 41, 59), width=4)
    lines = [
        "DISPATCH SLIP #ORD-70** | Ac** Su**** Co.",
        "Date: 2026-12-11 | Contact: jo**@ac**.co",
        "SKU-104  Sensor Module   x12   $45.00",
        "SKU-209  Shielded Cable  x10   $18.50",
        "TOTAL DUE: $725.00 | TAX-ID: US-94***",
    ]
    for i, ln in enumerate(lines):
        draw.text((520, 380 + i * 160), ln, fill=(15, 23, 42))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def export_results(records: list[dict[str, Any]], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    headers = ["doc_ref", "counterparty", "issue_date", "currency_total", "audit_status", "item_count"]

    csv_path = out_dir / "extracted_records.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=headers)
        w.writeheader()
        for r in records:
            w.writerow({
                "doc_ref": r["doc_ref"],
                "counterparty": r["counterparty"],
                "issue_date": r["issue_date"],
                "currency_total": f"{r['currency_total']:.2f}",
                "audit_status": r["audit_status"],
                "item_count": len(r.get("line_items", [])),
            })

    wb = Workbook()
    ws = wb.active
    ws.title = "Viewfinder Extractions"
    ws.freeze_panes = "A2"
    ws.append(headers)
    h_fill = PatternFill("solid", fgColor="0F172A")
    h_font = Font(color="FFFFFF", bold=True)
    for c in ws[1]:
        c.fill = h_fill
        c.font = h_font
        c.alignment = Alignment(horizontal="center")

    for r in records:
        ws.append([
            r["doc_ref"],
            r["counterparty"],
            r["issue_date"],
            float(r["currency_total"]),
            r["audit_status"],
            len(r.get("line_items", [])),
        ])
        ws.cell(ws.max_row, 4).number_format = "$#,##0.00"

    for col in ws.columns:
        max_len = max(len(str(c.value or "")) for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 5, 36)

    wb.save(out_dir / "extracted_records.xlsx")


def _offline_mock_llm(_payload: dict[str, Any]) -> str:
    return json.dumps({
        "doc_ref": "#ORD-70**",
        "counterparty": "Ac** Su**** Co.",
        "issue_date": "2026-12-11",
        "currency_total": 725.00,
        "audit_status": "Verified",
        "line_items": [
            {"sku": "SKU-104", "qty": 12, "unit_price": 45.00},
            {"sku": "SKU-209", "qty": 10, "unit_price": 18.50},
        ],
    })


def main() -> None:
    parser = argparse.ArgumentParser(description="Viewfinder crop + Vision LLM JSON extraction demo.")
    parser.add_argument("--output-dir", type=Path, default=Path("out"))
    args = parser.parse_args()

    raw_photo = build_synthetic_receipt_photo()
    cropped_jpg, rect = crop_viewfinder_region(
        raw_photo,
        preview_width=1080,
        preview_height=1920,
        norm_rect=(0.15, 0.14, 0.85, 0.84),
        max_dim=1600,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "viewfinder_cropped.jpg").write_bytes(cropped_jpg)

    use_live = bool(os.getenv("LLM_API_KEY", "").strip())
    record = extract_structured_document(cropped_jpg, transport_fn=None if use_live else _offline_mock_llm)
    export_results([record], args.output_dir)
    print(f"[OK] Crop box={rect} | Extracted={record['doc_ref']} | Total=${record['currency_total']:.2f}")


if __name__ == "__main__":
    main()
