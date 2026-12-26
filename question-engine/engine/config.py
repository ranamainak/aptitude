"""Configuration and difficulty specifications for the question engine."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Dict, Mapping, Tuple


@dataclass(frozen=True)
class DifficultySpec:
    key: str
    display_name: str
    default_count: int
    max_question_chars: int
    max_option_chars: int
    min_estimated_seconds: int
    max_estimated_seconds: int
    target_new_generators: int
    audience_summary: str


DIFFICULTY_SPECS: Dict[str, DifficultySpec] = {
    "kindergarten": DifficultySpec(
        key="kindergarten",
        display_name="Kindergarten",
        default_count=250,
        max_question_chars=180,
        max_option_chars=24,
        min_estimated_seconds=8,
        max_estimated_seconds=25,
        target_new_generators=4,
        audience_summary="Pre-K / LKG / UKG, CogAT Level 5-6 & OLSAT Level A (Ages 4-6): visual counting, patterns, 2x2 matrices, shapes, picture analogies, takeaway subtraction, and positional following directions.",
    ),
    "easy": DifficultySpec(
        key="easy",
        display_name="Easy",
        default_count=250,
        max_question_chars=260,
        max_option_chars=36,
        min_estimated_seconds=10,
        max_estimated_seconds=35,
        target_new_generators=4,
        audience_summary="Class 1-5 / Primary IMO & Reasoning Olympiads: arithmetic word problems, multiplication, place value, money & sharing, alphabet patterns, calendar basics, valid 12h clock math, shapes, and analogies.",
    ),
    "medium": DifficultySpec(
        key="medium",
        display_name="Medium",
        default_count=250,
        max_question_chars=360,
        max_option_chars=48,
        min_estimated_seconds=20,
        max_estimated_seconds=55,
        target_new_generators=5,
        audience_summary="Class 6-10 / NTSE MAT / JNVST / Sainik School: percentages, ratios, speed-distance-time, Pythagoras direction sense, direct blood relations, alphanumeric series, coding, HCF/LCM, mensuration, ages, and ranking.",
    ),
    "hard": DifficultySpec(
        key="hard",
        display_name="Hard",
        default_count=250,
        max_question_chars=580,
        max_option_chars=72,
        min_estimated_seconds=35,
        max_estimated_seconds=90,
        target_new_generators=5,
        audience_summary="Class 11-12 / Graduation / Campus Placements / Medical (UCAT QR & Decision Making, NEET Assertion-Reason) / SSC CGL / IBPS PO / CUET: time & work, SI/CI, mixtures, P&C, probability, coded blood relations, circular seating, DI tables, clinical dosage ratios, and Assertion-Reason.",
    ),
    "expert": DifficultySpec(
        key="expert",
        display_name="Expert",
        default_count=250,
        max_question_chars=760,
        max_option_chars=84,
        min_estimated_seconds=50,
        max_estimated_seconds=150,
        target_new_generators=5,
        audience_summary="IAS / IPS (UPSC CSE Prelims CSAT Paper II) / CAT / XAT / GATE Aptitude: alternating work, Bayes probability, stars & bars, second-order series, modular arithmetic & CSAT number system (unit digits, trailing zeros, LCM remainders), data sufficiency, 3-set Venn, painted cubes, DI caselets, critical reasoning, and circular tracks.",
    ),
}

DIFFICULTIES: Tuple[str, ...] = ("kindergarten", "easy", "medium", "hard", "expert")


def _parse_bool(value: str | None, default: bool) -> bool:
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _parse_int(value: str | None, default: int) -> int:
    if value is None or value.strip() == "":
        return default
    try:
        return int(value.strip())
    except ValueError:
        return default


def _parse_headers(raw: str | None) -> Dict[str, str]:
    if not raw or not raw.strip():
        return {}
    parsed = json.loads(raw)
    if not isinstance(parsed, Mapping):
        raise ValueError("BHAJJORAY_LLM_CUSTOM_HEADERS must be a JSON object")
    return {str(k): str(v) for k, v in parsed.items()}


@dataclass(frozen=True)
class LLMConfig:
    base_url: str = ""
    api_key: str = ""
    model: str = "qwen2.5-coder:14b"
    api_type: str = "openai_compat"  # openai_compat | ollama | azure_openai
    api_version: str = "2024-10-21"
    timeout_seconds: int = 120
    custom_headers: Dict[str, str] = field(default_factory=dict)
    judge_enabled: bool = True
    temperature: float = 0.65
    max_tokens: int = 4096

    @property
    def is_configured(self) -> bool:
        return bool(self.base_url.strip())

    @classmethod
    def from_env(cls) -> "LLMConfig":
        base_url = os.getenv("BHAJJORAY_LLM_BASE_URL", "").strip()
        api_key = os.getenv("BHAJJORAY_LLM_API_KEY", "").strip()
        model = os.getenv("BHAJJORAY_LLM_MODEL", "qwen2.5-coder:14b").strip() or "qwen2.5-coder:14b"
        api_type = os.getenv("BHAJJORAY_LLM_API_TYPE", "openai_compat").strip().lower()
        if api_type not in {"openai_compat", "ollama", "azure_openai"}:
            api_type = "openai_compat"
        api_version = os.getenv("BHAJJORAY_LLM_API_VERSION", "2024-10-21").strip() or "2024-10-21"
        timeout_seconds = max(15, _parse_int(os.getenv("BHAJJORAY_LLM_TIMEOUT"), 120))
        custom_headers = _parse_headers(os.getenv("BHAJJORAY_LLM_CUSTOM_HEADERS"))
        judge_enabled = _parse_bool(os.getenv("BHAJJORAY_LLM_JUDGE_ENABLED"), bool(base_url))
        try:
            temperature = float(os.getenv("BHAJJORAY_LLM_TEMPERATURE", "0.65"))
        except ValueError:
            temperature = 0.65
        max_tokens = max(512, _parse_int(os.getenv("BHAJJORAY_LLM_MAX_TOKENS"), 4096))
        return cls(
            base_url=base_url,
            api_key=api_key,
            model=model,
            api_type=api_type,
            api_version=api_version,
            timeout_seconds=timeout_seconds,
            custom_headers=custom_headers,
            judge_enabled=judge_enabled,
            temperature=temperature,
            max_tokens=max_tokens,
        )
