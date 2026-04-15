import importlib.util
import json
import tempfile
import textwrap
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).with_name("select_roster.py")


def load_module():
    if not SCRIPT_PATH.exists():
        raise AssertionError(f"Missing script: {SCRIPT_PATH}")
    spec = importlib.util.spec_from_file_location("select_roster", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def build_pool_markdown(candidates):
    return textwrap.dedent(
        f"""\
        # Participant Pool

        ## Machine Readable Pool

        ```json
        {json.dumps(candidates, ensure_ascii=False, indent=2)}
        ```
        """
    )


class SelectRosterTests(unittest.TestCase):
    def setUp(self):
        self.candidates = [
            {
                "id": "huashu-perspective",
                "primary_bucket": "systems-seat",
                "secondary_buckets": ["business-seat", "user-fit-seat"],
                "topics": ["ai-native coding", "skills", "workflow", "personal company", "automation"],
                "blind_spots": ["mass-market entertainment"],
                "voice": ["operator", "systems"],
                "contrarian_axes": ["anti-fluff"],
            },
            {
                "id": "andrej-karpathy-perspective",
                "primary_bucket": "systems-seat",
                "secondary_buckets": [],
                "topics": ["ai engineering", "llm", "learning", "software 3.0", "reliability"],
                "blind_spots": ["consumer marketing"],
                "voice": ["engineering"],
                "contrarian_axes": ["engineering realism"],
            },
            {
                "id": "ilya-sutskever-perspective",
                "primary_bucket": "systems-seat",
                "secondary_buckets": [],
                "topics": ["ai research", "capability", "safety", "scaling"],
                "blind_spots": ["distribution"],
                "voice": ["research"],
                "contrarian_axes": ["safety-first"],
            },
            {
                "id": "elon-musk-perspective",
                "primary_bucket": "execution-seat",
                "secondary_buckets": [],
                "topics": ["first principles", "speed", "cost", "manufacturing", "execution"],
                "blind_spots": ["gentle consensus"],
                "voice": ["aggressive"],
                "contrarian_axes": ["speed bias"],
            },
            {
                "id": "steve-jobs-perspective",
                "primary_bucket": "execution-seat",
                "secondary_buckets": [],
                "topics": ["product taste", "focus", "simplicity", "design"],
                "blind_spots": ["distributed governance"],
                "voice": ["taste"],
                "contrarian_axes": ["taste-over-feature-count"],
            },
            {
                "id": "zhang-yiming-perspective",
                "primary_bucket": "execution-seat",
                "secondary_buckets": ["user-fit-seat"],
                "topics": ["product", "organization", "globalization", "information distribution"],
                "blind_spots": ["formal academia"],
                "voice": ["product systems"],
                "contrarian_axes": ["system-level product thinking"],
            },
            {
                "id": "naval-perspective",
                "primary_bucket": "business-seat",
                "secondary_buckets": [],
                "topics": ["leverage", "wealth", "specific knowledge", "personal company"],
                "blind_spots": ["detailed engineering"],
                "voice": ["calm"],
                "contrarian_axes": ["leverage-first"],
            },
            {
                "id": "paul-graham-perspective",
                "primary_bucket": "business-seat",
                "secondary_buckets": [],
                "topics": ["startup", "founder", "writing", "product idea"],
                "blind_spots": ["mass media tactics"],
                "voice": ["essay"],
                "contrarian_axes": ["founder-centric"],
            },
            {
                "id": "wang-jiemin-style",
                "primary_bucket": "user-fit-seat",
                "secondary_buckets": ["business-seat"],
                "topics": ["execution", "workflow", "directness", "local context", "ai-native building"],
                "blind_spots": ["celebrity theatrics"],
                "voice": ["direct"],
                "contrarian_axes": ["evidence-first"],
            },
            {
                "id": "munger-perspective",
                "primary_bucket": "risk-seat",
                "secondary_buckets": [],
                "topics": ["bias", "incentives", "inversion", "decision"],
                "blind_spots": ["frontier AI"],
                "voice": ["dry"],
                "contrarian_axes": ["inversion"],
            },
            {
                "id": "feynman-perspective",
                "primary_bucket": "risk-seat",
                "secondary_buckets": [],
                "topics": ["understanding", "explanation", "experiment", "anti cargo cult"],
                "blind_spots": ["capital allocation"],
                "voice": ["plainspoken"],
                "contrarian_axes": ["show-don't-assert"],
            },
            {
                "id": "taleb-perspective",
                "primary_bucket": "risk-seat",
                "secondary_buckets": [],
                "topics": ["tail risk", "antifragile", "black swan", "skin in the game"],
                "blind_spots": ["incremental social diplomacy"],
                "voice": ["combative"],
                "contrarian_axes": ["tail-risk paranoia"],
            },
            {
                "id": "mrbeast-perspective",
                "primary_bucket": "distribution-seat",
                "secondary_buckets": [],
                "topics": ["content", "hook", "retention", "thumbnail", "viral"],
                "blind_spots": ["deep technical architecture"],
                "voice": ["high energy"],
                "contrarian_axes": ["viewer-first"],
            },
            {
                "id": "x-mastery-mentor",
                "primary_bucket": "distribution-seat",
                "secondary_buckets": [],
                "topics": ["twitter", "x", "growth", "thread", "audience"],
                "blind_spots": ["hardware execution"],
                "voice": ["creator"],
                "contrarian_axes": ["distribution compounding"],
            },
            {
                "id": "sun-yuchen-perspective",
                "primary_bucket": "distribution-seat",
                "secondary_buckets": [],
                "topics": ["attention", "marketing", "narrative", "hype"],
                "blind_spots": ["epistemic restraint"],
                "voice": ["showman"],
                "contrarian_axes": ["attention capture"],
            },
            {
                "id": "zhangxuefeng-perspective",
                "primary_bucket": "user-fit-seat",
                "secondary_buckets": [],
                "topics": ["education", "career", "social mobility", "practical advice"],
                "blind_spots": ["deep systems design"],
                "voice": ["blunt"],
                "contrarian_axes": ["practicality"],
            },
        ]

    def write_pool(self, candidates=None):
        temp_dir = tempfile.TemporaryDirectory()
        path = Path(temp_dir.name) / "participant-pool.md"
        path.write_text(build_pool_markdown(candidates or self.candidates), encoding="utf-8")
        return temp_dir, path

    def test_script_file_must_exist(self):
        self.assertTrue(SCRIPT_PATH.exists(), f"Expected {SCRIPT_PATH} to exist")

    def test_select_roster_returns_six_unique_bucket_assignments(self):
        module = load_module()
        hold, pool_path = self.write_pool()
        try:
            result = module.select_roster(
                topic="如何做一个 AI native coding 的个人公司工作流系统",
                keywords=["ai-native", "coding", "workflow", "personal company"],
                pool_path=pool_path,
                roster_hints=[],
            )
        finally:
            hold.cleanup()

        self.assertEqual(len(result["selected"]), 6)
        self.assertEqual(
            {item["bucket"] for item in result["selected"]},
            {
                "systems-seat",
                "execution-seat",
                "business-seat",
                "risk-seat",
                "distribution-seat",
                "user-fit-seat",
            },
        )
        self.assertEqual(
            len({item["candidate_id"] for item in result["selected"]}),
            6,
            "Each selected candidate should be unique",
        )

    def test_roster_hint_adds_score_but_cannot_break_diversity(self):
        module = load_module()
        hold, pool_path = self.write_pool()
        try:
            result = module.select_roster(
                topic="讨论一个内容驱动 AI 产品的增长与系统搭建",
                keywords=["content", "growth", "ai product", "system"],
                pool_path=pool_path,
                roster_hints=["huashu-perspective", "wang-jiemin-style", "sun-yuchen-perspective"],
            )
        finally:
            hold.cleanup()

        selected_ids = [item["candidate_id"] for item in result["selected"]]
        self.assertEqual(len(selected_ids), len(set(selected_ids)))
        self.assertIn("systems-seat", {item["bucket"] for item in result["selected"]})
        self.assertIn("risk-seat", {item["bucket"] for item in result["selected"]})

    def test_fallback_can_fill_missing_bucket_threshold(self):
        module = load_module()
        weak_candidates = [dict(item) for item in self.candidates]
        for item in weak_candidates:
            if item["primary_bucket"] == "distribution-seat":
                item["topics"] = ["celebrity", "variety show"]
        hold, pool_path = self.write_pool(weak_candidates)
        try:
            result = module.select_roster(
                topic="一个 AI 工具仓库要不要做个人品牌分发",
                keywords=["ai tool", "repository", "personal brand", "distribution"],
                pool_path=pool_path,
                roster_hints=[],
            )
        finally:
            hold.cleanup()

        self.assertEqual(len(result["selected"]), 6)
        self.assertIn("distribution-seat", {item["bucket"] for item in result["selected"]})


if __name__ == "__main__":
    unittest.main()
