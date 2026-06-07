import json
import unittest

from api.reporting import build_report_html, build_report_json
from api.schemas import AnalysisResult, EvidenceAsset, HistoryRecord, MediaMetadata


class ApiSupportTests(unittest.TestCase):
    def _result(self) -> AnalysisResult:
        return AnalysisResult(
            analysis_id="abc123",
            input_type="video",
            filename="clip.mp4",
            filesize=1024,
            verdict="Likely Fake",
            confidence_score=0.87,
            risk_level="likely_fake",
            summary_text="Likely manipulated.",
            flagged_frame_indices=[1, 3],
            frame_stats={"sampled_frames": 2, "fake_frames": 2, "uncertain_frames": 0, "real_frames": 0},
            evidence_paths=[EvidenceAsset(label="Frame timeline", kind="timeline", description="Sampled frames.")],
            created_at="2026-04-10T00:00:00Z",
            model_used="MULTIMODAL_EFFICIENTB0",
            media_metadata=MediaMetadata(
                filename="clip.mp4",
                filesize=1024,
                extension=".mp4",
                media_kind="video",
                duration_seconds=3.0,
                fps=24.0,
                frame_count=72,
                width=1280,
                height=720,
            ),
            frame_results=[
                {"frame_index": 0, "timestamp_label": "00:00", "fake_probability": 0.87, "risk_label": "Likely Fake"}
            ],
        )

    def test_analysis_result_serializes_nested_dataclasses(self):
        payload = self._result().to_dict()
        self.assertEqual(payload["media_metadata"]["filename"], "clip.mp4")
        self.assertEqual(payload["evidence_paths"][0]["label"], "Frame timeline")

    def test_history_record_from_result(self):
        record = HistoryRecord.from_result(self._result(), report_path="reports/clip.html")
        self.assertEqual(record.analysis_id, "abc123")
        self.assertEqual(record.report_path, "reports/clip.html")

    def test_report_builders_emit_content(self):
        result = self._result()
        report_json = build_report_json(result)
        report_html = build_report_html(result)
        self.assertEqual(json.loads(report_json)["analysis_id"], "abc123")
        self.assertIn("Deepfake Analysis Report", report_html)
        self.assertIn("Likely Fake", report_html)


if __name__ == "__main__":
    unittest.main()
