import io
import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image

from crop_geometry import crop_viewfinder_region, optimize_image_for_ai, project_viewfinder_crop
from vision_extractor import build_synthetic_receipt_photo, export_results, extract_structured_document, parse_vision_json


class TestViewfinderExtractor(unittest.TestCase):
    def test_fill_center_inverse_projection_accounts_for_letterbox_crop(self):
        # 4:3 sensor (1600x1200) inside tall 9:16 portrait preview (1080x1920)
        # scale = 1920/1200 = 1.6 -> scaled width = 2560, offset_x = (2560-1080)/2 = 740px
        rect = project_viewfinder_crop(
            sensor_width=1600,
            sensor_height=1200,
            preview_width=1080,
            preview_height=1920,
            norm_rect=(0.0, 0.25, 1.0, 0.75),
            margin_ratio=0.0,
            min_margin_px=0,
        )
        # Center strip of sensor horizontally: [740/1.6 .. (1080+740)/1.6] = [462.5 .. 1137.5]
        self.assertAlmostEqual(rect.left, 462, delta=2)
        self.assertAlmostEqual(rect.right, 1138, delta=2)
        self.assertAlmostEqual(rect.top, 300, delta=2)
        self.assertAlmostEqual(rect.bottom, 900, delta=2)

    def test_optimize_image_downscales_exceeding_max_dim(self):
        raw = build_synthetic_receipt_photo()  # 2400x1800
        opt = optimize_image_for_ai(raw, max_dim=1200, quality=80)
        out_img = Image.open(io.BytesIO(opt))
        self.assertEqual(max(out_img.size), 1200)

    def test_vision_json_parse_and_excel_export(self):
        raw = build_synthetic_receipt_photo()
        cropped, _ = crop_viewfinder_region(raw, 1080, 1920, (0.15, 0.15, 0.85, 0.85))
        fenced = '```json\n{"doc_ref":"#ORD-70**","counterparty":"Ac** Su**** Co.","issue_date":"2026-12-11","currency_total":725.0,"line_items":[{"sku":"A","qty":1,"unit_price":725.0}]}\n```'
        parsed = extract_structured_document(cropped, transport_fn=lambda _p: fenced)
        self.assertEqual(parsed["doc_ref"], "#ORD-70**")
        self.assertEqual(parsed["currency_total"], 725.0)
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp)
            export_results([parsed], out_dir)
            self.assertTrue((out_dir / "extracted_records.xlsx").exists())
            self.assertTrue((out_dir / "extracted_records.csv").exists())

        with self.assertRaises(ValueError):
            parse_vision_json("invalid output without json")


if __name__ == "__main__":
    unittest.main()
