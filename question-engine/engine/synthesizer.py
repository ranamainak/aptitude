"""Azure-container LLM script synthesizer with sandbox verification, self-repair, and judge audit."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .config import DifficultySpec, LLMConfig
from .llm_client import LLMClient, LLMError, extract_json_object, extract_python_code
from .sandbox import fuzz_test_script
from .taxonomy import get_taxonomy_for

SYSTEM_PROMPT = """You are a senior Python educator and competitive-exam author.
Your job is to write a SAFE, PURE-PYTHON daily question generator module.

STRICT RULES:
1. Allowed imports ONLY: math, random, fractions, decimal, itertools, datetime, string, collections, statistics, engine.corpus.
   DO NOT import os, sys, json, re, subprocess, pathlib, urllib, or anything else.
2. NEVER call eval, exec, compile, open, input, getattr, setattr, globals, locals, vars, or access __dunder__ attributes.
3. Every generator function MUST take exactly ONE parameter `rng: random.Random` and use `rng` (never module-level random) for ALL randomness.
4. Use `engine.corpus` extensively for rich dynamic variety:
   - Lists: PEOPLE, CITIES, VENUES, PROFESSIONS, COMPANIES, DEPARTMENTS, VEHICLES_TEXT, MONTHS, DAYS_OF_WEEK, ITEMS_WITH_PRICES, CURRENCIES, EMOJI_CATEGORIES, CATEGORY_DISPLAY_NAMES, SHAPE_FACTS, VISUAL_ASSOCIATIONS, VERBAL_ANALOGIES, ODD_ONE_OUT_GROUPS
   - Helpers: sample_distinct(seq, k, rng), format_number(value, decimals=0, prefix="", suffix=""), numeric_distractors(correct, rng, mistake_candidates=..., allow_negative=False, prefix="", suffix="", decimals=0, min_value=None, max_value=None), ratio_distractors(a, b, rng), fraction_distractors(num, den, rng), format_time_12h(hour, minute), time_12h_distractors(hour, minute, rng), build_question(topic=..., subtopic=..., question=..., correct_answer=..., distractors=..., explanation=..., rng=..., estimated_seconds=...)
5. Every generator MUST return the exact dict produced by `build_question(...)` with:
   - 4 strictly distinct, non-empty options
   - 100% mathematically verified answer computed in Python
   - Clear, concise step-by-step explanation matching the wording
   - High input diversity (at least 80% unique questions across random seeds!)
6. Export a top-level list named `GENERATORS = [gen_..., gen_..., ...]` containing all generator functions.
7. Output ONLY a single ```python ... ``` code block with no commentary outside it.
"""


def _build_user_prompt(
    spec: DifficultySpec,
    run_date: str,
    recent_archetypes: List[str],
) -> str:
    taxonomy_lines = "\n".join(
        f"- {topic} / {subtopic}: {hint}" for topic, subtopic, hint in get_taxonomy_for(spec.key)
    )
    avoid_block = (
        "\n".join(f"- {item}" for item in recent_archetypes[-30:])
        if recent_archetypes
        else "- (none yet; pick creative fresh scenarios)"
    )
    return f"""Date: {run_date}
Difficulty: {spec.display_name} ({spec.key})
Audience & Calibration: {spec.audience_summary}
Constraints:
- Write exactly {spec.target_new_generators} brand-new, creative generator functions in `GENERATORS`.
- Max question length: {spec.max_question_chars} characters.
- Max option length: {spec.max_option_chars} characters.
- `estimated_seconds` must be between {spec.min_estimated_seconds} and {spec.max_estimated_seconds}.
- Prefer real-world word problems, varied names/places/items from `engine.corpus`, and mistake-based distractors.

Topic taxonomy for {spec.display_name}:
{taxonomy_lines}

Recent archetypes to AVOID repeating verbatim (invent fresh twists/contexts):
{avoid_block}

Return ONLY the complete Python module inside a ```python ... ``` fence."""


def _build_judge_prompt(spec: DifficultySpec, samples: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    slim = [
        {
            "topic": q["topic"],
            "subtopic": q["subtopic"],
            "question": q["question"],
            "options": q["options"],
            "correct_option": q["options"][q["correct_index"]],
            "explanation": q["explanation"],
        }
        for q in samples[:8]
    ]
    return [
        {
            "role": "system",
            "content": (
                "You are a strict QA reviewer verifying aptitude test questions. "
                "Check whether each question is unambiguous, matches its stated difficulty, "
                "has a mathematically/logically CORRECT answer in `correct_option`, and has a clear explanation. "
                'Respond ONLY with JSON: {"approved": true/false, "issues": ["..."]}.'
            ),
        },
        {
            "role": "user",
            "content": (
                f"Difficulty: {spec.display_name}\n"
                f"Samples:\n{json.dumps(slim, ensure_ascii=False, indent=2)}"
            ),
        },
    ]


def synthesize_daily_script(
    *,
    client: LLMClient,
    config: LLMConfig,
    spec: DifficultySpec,
    run_date: str,
    recent_archetypes: List[str],
    engine_root: Path,
    max_attempts: int = 3,
    fuzz_seeds: int = 40,
    base_seed: int = 20261226,
) -> Tuple[Optional[str], Dict[str, Any]]:
    """Generate, sandbox-verify, optionally judge, and auto-repair a daily Python script."""
    messages: List[Dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": _build_user_prompt(spec, run_date, recent_archetypes)},
    ]

    last_report: Dict[str, Any] = {"status": "failed", "attempts": 0, "errors": []}

    for attempt in range(1, max_attempts + 1):
        try:
            raw_reply = client.chat(messages)
        except LLMError as exc:
            last_report = {"status": "llm_error", "attempts": attempt, "errors": [str(exc)]}
            return None, last_report

        source = extract_python_code(raw_reply)
        ok, report, samples = fuzz_test_script(
            source,
            spec,
            engine_root,
            seeds=fuzz_seeds,
            timeout_sec=12,
            base_seed=base_seed + attempt * 17,
        )

        if not ok:
            err_text = "\n".join(report.get("errors", [])[:6])
            last_report = {
                "status": "sandbox_rejected",
                "stage": report.get("stage"),
                "attempts": attempt,
                "errors": report.get("errors", []),
            }
            if attempt < max_attempts:
                messages.append({"role": "assistant", "content": f"```python\n{source}```"})
                messages.append(
                    {
                        "role": "user",
                        "content": (
                            f"Verification failed at stage '{report.get('stage')}'. "
                            f"Fix ALL issues below and return the complete corrected module in a ```python ... ``` block:\n\n{err_text}"
                        ),
                    }
                )
            continue

        # Optional LLM-as-a-Judge semantic sanity audit
        judge_info: Dict[str, Any] = {"enabled": False, "approved": True, "issues": []}
        if config.judge_enabled and samples:
            try:
                judge_reply = client.chat(
                    _build_judge_prompt(spec, samples),
                    temperature=0.1,
                    max_tokens=600,
                )
                verdict = extract_json_object(judge_reply)
                approved = bool(verdict.get("approved", True))
                issues = [str(i) for i in verdict.get("issues", [])][:5]
                judge_info = {"enabled": True, "approved": approved, "issues": issues}
                if not approved:
                    last_report = {
                        "status": "judge_rejected",
                        "attempts": attempt,
                        "errors": issues,
                        "judge": judge_info,
                    }
                    if attempt < max_attempts:
                        messages.append({"role": "assistant", "content": f"```python\n{source}```"})
                        messages.append(
                            {
                                "role": "user",
                                "content": (
                                    "QA reviewer found logic/clarity issues in rendered samples:\n- "
                                    + "\n- ".join(issues)
                                    + "\nFix the generator logic and return the complete updated module in a ```python ... ``` block."
                                ),
                            }
                        )
                    continue
            except Exception as exc:
                # Never fail a sandbox-verified script solely because the optional judge returned malformed JSON
                judge_info = {"enabled": True, "approved": True, "issues": [], "warning": str(exc)}

        return source, {
            "status": "accepted",
            "attempts": attempt,
            "generators": report.get("generators", []),
            "judge": judge_info,
        }

    return None, last_report
