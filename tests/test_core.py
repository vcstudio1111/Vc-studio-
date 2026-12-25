import unittest

from reel_brief_kit.core import (
    Brief,
    BriefError,
    build_plan,
    normalize_hashtags,
    render_markdown,
    scene_timings,
)

VALID_BRIEF = {
    "creator_name": "Suruj",
    "service": "personalized AI videos",
    "audience": "creators and small businesses",
    "hook": "Stop scrolling — this video was made with AI.",
    "magic_moment": "he snaps his fingers and a superbike appears beside him",
    "cta": "Message me to get a video like this made for you.",
    "duration_seconds": 36,
    "hashtags": ["AI video", "#AIVideo", "ReelsIndia"],
}


class BriefValidationTests(unittest.TestCase):
    def test_valid_brief_uses_defaults(self):
        brief = Brief.from_dict(VALID_BRIEF)
        self.assertEqual(brief.style, "selfie-vlog")
        self.assertEqual(brief.language, "Hindi")
        self.assertEqual(brief.hashtags, ("#AIvideo", "#ReelsIndia"))

    def test_missing_required_field_is_rejected(self):
        data = {key: value for key, value in VALID_BRIEF.items() if key != "hook"}
        with self.assertRaisesRegex(BriefError, "hook is required"):
            Brief.from_dict(data)

    def test_unknown_field_is_rejected(self):
        with self.assertRaisesRegex(BriefError, "Unknown field"):
            Brief.from_dict({**VALID_BRIEF, "surprise": True})

    def test_unsupported_style_is_rejected(self):
        with self.assertRaisesRegex(BriefError, "style must be one of"):
            Brief.from_dict({**VALID_BRIEF, "style": "cinematic-epic"})

    def test_duration_bounds_are_enforced(self):
        for duration in (9, 181, "36", True):
            with self.subTest(duration=duration):
                with self.assertRaises(BriefError):
                    Brief.from_dict({**VALID_BRIEF, "duration_seconds": duration})

    def test_non_object_brief_is_rejected(self):
        with self.assertRaisesRegex(BriefError, "JSON object"):
            Brief.from_dict(["not", "an", "object"])


class PlanTests(unittest.TestCase):
    def test_scene_timings_always_sum_to_duration(self):
        for duration in (10, 27, 36, 45, 60, 179, 180):
            with self.subTest(duration=duration):
                self.assertEqual(sum(scene_timings(duration)), duration)

    def test_plan_scenes_are_contiguous(self):
        plan = build_plan(Brief.from_dict(VALID_BRIEF))
        self.assertEqual(
            [scene["name"] for scene in plan["scenes"]],
            ["Hook", "Magic moment", "Showcase", "Call to action"],
        )
        for previous, current in zip(plan["scenes"], plan["scenes"][1:]):
            self.assertEqual(previous["end_seconds"], current["start_seconds"])
        self.assertEqual(plan["scenes"][-1]["end_seconds"], 36)

    def test_caption_includes_hook_cta_and_hashtags(self):
        plan = build_plan(Brief.from_dict(VALID_BRIEF))
        self.assertIn(VALID_BRIEF["hook"], plan["caption"])
        self.assertIn(VALID_BRIEF["cta"], plan["caption"])
        self.assertIn("#AIvideo #ReelsIndia", plan["caption"])

    def test_contact_only_appears_when_provided(self):
        without = build_plan(Brief.from_dict(VALID_BRIEF))
        self.assertNotIn("example.com", without["caption"])
        with_contact = build_plan(
            Brief.from_dict({**VALID_BRIEF, "contact": "hello@example.com"})
        )
        self.assertIn("hello@example.com", with_contact["caption"])

    def test_markdown_render_contains_every_section(self):
        markdown = render_markdown(build_plan(Brief.from_dict(VALID_BRIEF)))
        for heading in ("## Shot list", "## Caption", "## Pinned comment",
                        "## Client enquiry reply"):
            self.assertIn(heading, markdown)


class HashtagTests(unittest.TestCase):
    def test_normalize_hashtags_cleans_and_deduplicates(self):
        self.assertEqual(
            normalize_hashtags(["#AI Video", "aivideo", "  ", "#Reels_India!"]),
            ["#AIVideo", "#Reels_India"],
        )


if __name__ == "__main__":
    unittest.main()
