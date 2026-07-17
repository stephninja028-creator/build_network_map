from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
BUILDER_PATH = SKILL_DIR / "scripts" / "build_story_map.py"
FIXTURE_PATH = SKILL_DIR / "evals" / "fixtures" / "wuxia.json"

SPEC = importlib.util.spec_from_file_location("build_story_map", BUILDER_PATH)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError(f"Could not import builder from {BUILDER_PATH}")
BUILDER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BUILDER)


class StoryMapBuilderTests(unittest.TestCase):
    def setUp(self) -> None:
        self.data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))

    def test_fixture_is_valid(self) -> None:
        self.assertEqual(BUILDER.validate_data(self.data), [])

    def test_builds_self_contained_html(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "射雕英雄传-人物关系图.html"
            BUILDER.build(FIXTURE_PATH, output)
            html = output.read_text(encoding="utf-8")

        self.assertIn("射雕英雄传", html)
        self.assertIn("const data=", html)
        self.assertNotIn("__STORY_RELATIONSHIP_DATA__", html)
        self.assertNotIn("<script src=", html)
        self.assertNotIn("<link rel=", html)

    def test_accepts_evidenced_minor_character_without_relationship(self) -> None:
        expanded = copy.deepcopy(self.data)
        expanded["people"].append(
            {
                "id": "minor-messenger",
                "name": "报信军士",
                "aliases": [],
                "entityKind": "unnamed-individual",
                "presence": "appeared",
                "gender": "unknown",
                "role": "一次出场的小人物",
                "group": "金国赵王府",
                "clusterIds": ["jin-court"],
                "description": "只负责送信，没有足够证据建立人物关系。",
                "importance": 1,
                "firstAppearance": "测试单元6",
                "lastAppearance": "测试单元6",
                "appearanceRefs": ["测试单元6"],
                "evidence": [
                    {"ref": "测试单元6", "kind": "appears", "note": "进入场景送信。", "sourceIndex": 0}
                ],
            }
        )
        expanded["coverage"]["discoveredAppeared"] = 8
        expanded["coverage"]["includedAppeared"] = 8
        self.assertEqual(BUILDER.validate_data(expanded), [])

    def test_supports_more_than_twenty_four_people(self) -> None:
        expanded = copy.deepcopy(self.data)
        for index in range(30):
            expanded["people"].append(
                {
                    "id": f"minor-{index}",
                    "name": f"小人物{index}",
                    "aliases": [],
                    "entityKind": "unnamed-individual",
                    "presence": "appeared",
                    "gender": "unknown",
                    "role": "完整度测试人物",
                    "group": "主线人物",
                    "clusterIds": ["central"],
                    "description": "用于验证全量模式不再受二十四人上限约束。",
                    "importance": 1,
                    "firstAppearance": "测试单元7",
                    "lastAppearance": "测试单元7",
                    "appearanceRefs": ["测试单元7"],
                    "evidence": [
                        {"ref": "测试单元7", "kind": "appears", "note": "测试记录。", "sourceIndex": 0}
                    ],
                }
            )
        expanded["coverage"]["discoveredAppeared"] = 37
        expanded["coverage"]["includedAppeared"] = 37
        self.assertEqual(BUILDER.validate_data(expanded), [])

    def test_rejects_unearned_verified_coverage(self) -> None:
        invalid = copy.deepcopy(self.data)
        invalid["coverage"]["discoveredAppeared"] = 10
        errors = BUILDER.validate_data(invalid)
        self.assertTrue(any("coverage must meet" in error for error in errors))

    def test_rejects_reference_only_verified_claim(self) -> None:
        invalid = copy.deepcopy(self.data)
        invalid["scope"]["corpusAccess"] = "reference-only"
        errors = BUILDER.validate_data(invalid)
        self.assertTrue(any("reference-only corpus access" in error for error in errors))

    def test_rejects_appeared_person_without_evidence(self) -> None:
        invalid = copy.deepcopy(self.data)
        invalid["people"][0]["evidence"] = []
        errors = BUILDER.validate_data(invalid)
        self.assertTrue(any("has no appears evidence" in error for error in errors))

    def test_rejects_identity_label_shared_by_two_people(self) -> None:
        invalid = copy.deepcopy(self.data)
        invalid["people"][1]["aliases"].append(invalid["people"][0]["name"])
        errors = BUILDER.validate_data(invalid)
        self.assertTrue(any("identity label" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
