[English](README.md) | [简体中文](README.zh-CN.md) | [العربية](README.ar.md)

# Camera Viewfinder Inverse-Matrix Crop & Vision LLM Extractor

[![CI](https://github.com/mrhusiling/viewfinder-crop-llm-extractor/actions/workflows/ci.yml/badge.svg)](https://github.com/mrhusiling/viewfinder-crop-llm-extractor/actions/workflows/ci.yml)
[![Live Portfolio](https://img.shields.io/badge/Interactive_Portfolio-mrhusiling.github.io-059669?style=flat-square)](https://mrhusiling.github.io)
[![NDA Privacy](https://img.shields.io/badge/Privacy-NDA_Masked_(**)-0B132B?style=flat-square)](https://github.com/mrhusiling)

> **Map mobile/web `FILL_CENTER` viewfinder overlay coordinates accurately back to rotated camera sensor bitmaps, optimize payloads via EXIF-safe LANCZOS resizing, and extract strict JSON into styled Excel workbooks.**

---

## Live Execution & Deliverable Preview

![Live Execution Demo](assets/demo.gif)

### Before → After Verified Deliverable

![Before and After Preview](assets/preview.png)

> **NDA Privacy Notice:** All sample client names, reference numbers, domains, and emails use `**` masking to protect client confidentiality. No source credentials or private endpoints are included.

---

## Who Needs This & Client Pain Points

| Typical Client | Manual Bottleneck | Automated Outcome |
| :--- | :--- | :--- |
| **Field Capture & Expense Apps** | Naive percentage crops clip receipt totals when a 4:3 sensor renders inside a 16:9 viewfinder | Applies exact `max(pw/rw, ph/rh)` scale and center-offset inverse projection |
| **Multimodal API Engineers** | Uploading raw 12MP phone photos burns tokens and slows Vision LLM inference | Caps longest edge to `1600px` with EXIF auto-orientation before base64 encoding |
| **Operations & Accounting Teams** | Vision models often wrap JSON responses inside markdown backticks | Deterministically strips fences, validates numeric totals, and writes formatted `.xlsx` |

---

## Features & Pipeline Architecture

```mermaid
flowchart LR
    A["4:3 Camera Sensor + 9:16 UI Overlay"] --> B["FILL_CENTER Inverse Matrix + 7% Margin"]
    B --> C["EXIF Transpose + LANCZOS Max-1600px JPEG"]
    C --> D["Generic Vision LLM Endpoint (env LLM_API_KEY)"]
    D --> E["Strict JSON Fence Stripper + .xlsx / .csv"]
```

- **Exact `FILL_CENTER` Inverse Math:** Accounts for 90°/270° sensor rotation swaps and preview letterboxing offsets.
- **Elastic 7% Safety Margin:** Expands cropped regions by at least `28px` so tight bounding boxes never slice border text.
- **Zero Hardcoded Keys:** Reads `LLM_API_KEY` and `LLM_BASE_URL` cleanly from environment variables with offline CI mock transport.
- **Styled Excel + BOM CSV:** Exports line-item counts and `$#,##0.00` totals cleanly.

---

## Core Code Highlights

```python
scale = max(preview_width / float(rot_w), preview_height / float(rot_h))
offset_x = (rot_w * scale - preview_width) / 2.0
offset_y = (rot_h * scale - preview_height) / 2.0
raw_left = (norm_l * preview_width + offset_x) / scale
raw_right = (norm_r * preview_width + offset_x) / scale
```

---

## Quick Start & Automated Tests

```bash
pip install -r requirements.txt
python vision_extractor.py --output-dir out
# Run unit test suite:
python -m unittest discover -s tests -v
```

---

## Want a Custom Automation Pipeline?

Send 1–2 representative sample files or requirements via [mrhusiling.github.io](https://mrhusiling.github.io#estimator) (or email `mr.husiling@gmail.com`) to get a **free 20-row sample preview** before ordering.
