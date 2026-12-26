"""Unit tests for the Bhajjoray daily Python question engine."""

from __future__ import annotations

import json
import random
import re
import sys
import tempfile
import unittest
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent.parent
if str(ENGINE_ROOT) not in sys.path:
    sys.path.insert(0, str(ENGINE_ROOT))

from engine.config import DIFFICULTIES, DIFFICULTY_SPECS, LLMConfig
from engine.corpus import format_time_12h, numeric_distractors, ratio_distractors
from engine.evergreen import EVERGREEN_BY_DIFFICULTY
from engine.pipeline import run_daily_pipeline
from engine.sandbox import fuzz_test_script, validate_python_source, validate_question_dict
from engine.synthesizer import synthesize_daily_script


class MockLLMClient:
    """Deterministic fake LLM client to verify synthesis + self-repair loop."""

    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)
        self.calls = 0

    def chat(self, messages, **kwargs) -> str:
        idx = min(self.calls, len(self._responses) - 1)
        self.calls += 1
        return self._responses[idx]


class TestQuestionEngine(unittest.TestCase):
    def test_all_evergreen_generators_valid_and_diverse(self) -> None:
        for level in DIFFICULTIES:
            spec = DIFFICULTY_SPECS[level]
            gens = EVERGREEN_BY_DIFFICULTY[level]
            min_expected = 12 if level == "kindergarten" else 14
            self.assertGreaterEqual(len(gens), min_expected, f"{level} should have at least {min_expected} generators")
            for fn in gens:
                unique = set()
                for seed in range(40):
                    rng = random.Random(1000 + seed * 17)
                    q = fn(rng)
                    errs = validate_question_dict(q, spec)
                    self.assertEqual(errs, [], f"{level}.{fn.__name__} seed {seed}: {errs}")
                    unique.add(" ".join(q["question"].lower().split()))
                    # Check clock times never contain invalid 0:00 or >= 13:00
                    if q["topic"] == "Time":
                        for opt in q["options"]:
                            m = re.fullmatch(r"(\d+):(\d{2})", opt)
                            self.assertIsNotNone(m, f"Bad time option: {opt}")
                            h, mm = int(m.group(1)), int(m.group(2))
                            self.assertTrue(1 <= h <= 12 and 0 <= mm <= 59, f"Invalid 12h time: {opt}")
                self.assertGreaterEqual(
                    len(unique),
                    15,
                    f"{level}.{fn.__name__} produced low diversity: {len(unique)}/40",
                )

    def test_numeric_and_ratio_distractors_quality(self) -> None:
        rng = random.Random(42)
        large = numeric_distractors(50000, rng, prefix="$")
        self.assertEqual(len(large), 3)
        self.assertEqual(len(set(large)), 3)
        self.assertNotIn("$50000", large)
        neg = numeric_distractors(-5, rng, allow_negative=True)
        self.assertEqual(len(neg), 3)
        self.assertNotIn("-5", neg)
        rat = ratio_distractors(2, 3, rng)
        self.assertEqual(len(rat), 3)
        self.assertNotIn("2:3", rat)
        self.assertEqual(format_time_12h(12, 60), "1:00")
        self.assertEqual(format_time_12h(1, -60), "12:00")

    def test_ast_sandbox_blocks_unsafe_code(self) -> None:
        bad_import = "import os\ndef generate(rng): return {}\n"
        ok, errs = validate_python_source(bad_import)
        self.assertFalse(ok)
        self.assertTrue(any("os" in e for e in errs))

        bad_eval = "def generate(rng): return eval('1+1')\n"
        ok, errs = validate_python_source(bad_eval)
        self.assertFalse(ok)
        self.assertTrue(any("eval" in e for e in errs))

        bad_dunder = "def generate(rng): return rng.__class__\n"
        ok, errs = validate_python_source(bad_dunder)
        self.assertFalse(ok)
        self.assertTrue(any("__class__" in e for e in errs))

    def test_subprocess_sandbox_catches_infinite_loop(self) -> None:
        loop_code = (
            "def gen_hang(rng):\n"
            "    while True:\n"
            "        pass\n"
            "GENERATORS = [gen_hang]\n"
        )
        ok, report, _ = fuzz_test_script(
            loop_code,
            DIFFICULTY_SPECS["easy"],
            ENGINE_ROOT,
            seeds=2,
            timeout_sec=2,
        )
        self.assertFalse(ok)
        self.assertIn("timed out", " ".join(report["errors"]).lower())

    def test_synthesizer_self_repairs_broken_script(self) -> None:
        broken_first = """```python
import os
GENERATORS = []
```"""
        fixed_second = """```python
from engine.corpus import PEOPLE, ITEMS_WITH_PRICES, build_question, numeric_distractors

def gen_fresh_books(rng):
    person = rng.choice(PEOPLE)
    item = rng.choice(ITEMS_WITH_PRICES)[0]
    a = rng.randint(5, 30)
    b = rng.randint(5, 30)
    ans = a + b
    return build_question(
        topic="Arithmetic",
        subtopic="Daily Story Sum",
        question=f"{person} bought {a} {item} items on Monday and {b} on Tuesday. Total?",
        correct_answer=str(ans),
        distractors=numeric_distractors(ans, rng, min_value=1),
        explanation=f"{a} + {b} = {ans}.",
        rng=rng,
        estimated_seconds=18,
    )

GENERATORS = [gen_fresh_books]
```"""
        judge_ok = '{"approved": true, "issues": []}'
        client = MockLLMClient([broken_first, fixed_second, judge_ok])
        cfg = LLMConfig(base_url="http://mock", judge_enabled=True)
        source, report = synthesize_daily_script(
            client=client,
            config=cfg,
            spec=DIFFICULTY_SPECS["easy"],
            run_date="2026-12-26",
            recent_archetypes=[],
            engine_root=ENGINE_ROOT,
            fuzz_seeds=20,
        )
        self.assertIsNotNone(source)
        self.assertEqual(report["status"], "accepted")
        self.assertEqual(report["attempts"], 2)

    def test_full_offline_pipeline_outputs_v2_and_legacy_v1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "out"
            scripts_dir = root / "scripts"
            hist_file = root / "history.json"
            report = run_daily_pipeline(
                levels=DIFFICULTIES,
                count_per_level=40,
                output_dir=out_dir,
                scripts_dir=scripts_dir,
                history_file=hist_file,
                run_date="2026-12-26",
                offline=True,
            )
            self.assertEqual(len(report["levels"]), 5)
            manifest = json.loads((out_dir / "v2" / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["schema_version"], 2)
            for lvl in DIFFICULTIES:
                self.assertIn(lvl, manifest["levels"])
                pack = json.loads((out_dir / "v2" / f"{lvl}_questions.json").read_text(encoding="utf-8"))
                self.assertEqual(pack["count"], 40)
                self.assertEqual(len(pack["questions"]), 40)
                uids = {q["uid"] for q in pack["questions"]}
                self.assertEqual(len(uids), 40)
                for q in pack["questions"]:
                    self.assertEqual(len(set(q["options"])), 4)
                    self.assertTrue(0 <= q["correct_index"] <= 3)
                    self.assertTrue(q["explanation"].strip())

            # Legacy v1 compatibility files
            for legacy_lvl in ("hard", "expert"):
                leg = json.loads((out_dir / f"{legacy_lvl}_questions.json").read_text(encoding="utf-8"))
                self.assertEqual(len(leg), 40)
                for item in leg:
                    self.assertEqual(set(item.keys()), {"Question", "Answer", "Type"})


if __name__ == "__main__":
    unittest.main()
