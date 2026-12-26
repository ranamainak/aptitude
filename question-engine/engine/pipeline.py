"""End-to-end daily pack compilation pipeline (v2 + legacy v1 compatibility)."""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import random
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from . import SCHEMA_VERSION
from .config import DIFFICULTIES, DIFFICULTY_SPECS, DifficultySpec, LLMConfig
from .evergreen import EVERGREEN_BY_DIFFICULTY
from .llm_client import LLMClient
from .sandbox import execute_script_for_batch, validate_question_dict
from .synthesizer import synthesize_daily_script

_WS_RE = re.compile(r"\s+")


def _normalize_text(text: str) -> str:
    return _WS_RE.sub(" ", text.strip().lower())


def _question_uid(level_key: str, question_text: str) -> str:
    digest = hashlib.sha1(f"{level_key}|{_normalize_text(question_text)}".encode("utf-8")).hexdigest()
    return f"{level_key[:2]}_{digest[:12]}"


def _seed_from_date(run_date: str, level_key: str) -> int:
    digest = hashlib.sha256(f"{run_date}:{level_key}".encode("utf-8")).hexdigest()
    return int(digest[:12], 16)


def _load_history(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {"runs": {}}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("runs"), dict):
            return data
    except Exception:
        pass
    return {"runs": {}}


def _save_history(path: Path, history: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Keep last 60 days to keep repo history tidy
    sorted_dates = sorted(history.get("runs", {}).keys())[-60:]
    trimmed = {"runs": {d: history["runs"][d] for d in sorted_dates}}
    path.write_text(json.dumps(trimmed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _recent_archetypes(history: Dict[str, Any], level_key: str, limit: int = 30) -> List[str]:
    items: List[str] = []
    for run_date in sorted(history.get("runs", {}).keys(), reverse=True):
        level_entry = history["runs"][run_date].get(level_key, {})
        for g in level_entry.get("generators", []):
            label = f"{g.get('topic', '')} :: {g.get('name', '')}".strip(" :")
            if label and label not in items:
                items.append(label)
        if len(items) >= limit:
            break
    return items[:limit]


def _load_recent_scripts(scripts_dir: Path, level_key: str, run_date: str, max_days: int = 7) -> List[Tuple[str, str]]:
    """Return list of (date_str, source_code) for recent validated scripts excluding today."""
    if not scripts_dir.exists():
        return []
    found: List[Tuple[str, str]] = []
    for entry in sorted(scripts_dir.iterdir(), reverse=True):
        if not entry.is_dir() or entry.name >= run_date:
            continue
        candidate = entry / f"{level_key}.py"
        if candidate.exists():
            try:
                found.append((entry.name, candidate.read_text(encoding="utf-8")))
            except Exception:
                continue
        if len(found) >= max_days:
            break
    return found


def _harvest_evergreen(spec: DifficultySpec, target_count: int, seed: int) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    generators = EVERGREEN_BY_DIFFICULTY[spec.key]
    collected: List[Dict[str, Any]] = []
    per_gen = max(4, (target_count + len(generators) - 1) // len(generators))
    for _round in range(3):
        for fn in generators:
            for _ in range(per_gen):
                try:
                    q = fn(rng)
                except Exception:
                    continue
                if not validate_question_dict(q, spec):
                    collected.append(q)
        if len(collected) >= target_count * 2:
            break
    return collected


def _select_balanced_unique(
    candidates: Sequence[Dict[str, Any]],
    level_key: str,
    target_count: int,
    seed: int,
) -> List[Dict[str, Any]]:
    """Deduplicate by normalized question text and round-robin across topics."""
    seen: set[str] = set()
    by_topic: Dict[str, List[Dict[str, Any]]] = defaultdict(list)

    for q in candidates:
        norm = _normalize_text(q["question"])
        if norm in seen:
            continue
        seen.add(norm)
        enriched = dict(q)
        enriched["uid"] = _question_uid(level_key, q["question"])
        by_topic[q["topic"]].append(enriched)

    rng = random.Random(seed)
    topic_keys = sorted(by_topic.keys())
    for k in topic_keys:
        rng.shuffle(by_topic[k])

    selected: List[Dict[str, Any]] = []
    idx_map = {k: 0 for k in topic_keys}
    while len(selected) < target_count:
        added_any = False
        for k in topic_keys:
            pos = idx_map[k]
            if pos < len(by_topic[k]):
                selected.append(by_topic[k][pos])
                idx_map[k] = pos + 1
                added_any = True
                if len(selected) >= target_count:
                    break
        if not added_any:
            break

    rng.shuffle(selected)
    return selected


def run_daily_pipeline(
    *,
    levels: Sequence[str],
    count_per_level: int,
    output_dir: Path,
    scripts_dir: Path,
    history_file: Path,
    run_date: Optional[str] = None,
    offline: bool = False,
    llm_config: Optional[LLMConfig] = None,
) -> Dict[str, Any]:
    """Run the full daily synthesis + verification + pack build pipeline."""
    engine_root = Path(__file__).resolve().parent.parent
    date_str = run_date or dt.date.today().isoformat()
    batch_id = f"{date_str}-{hashlib.sha1(date_str.encode()).hexdigest()[:6]}"
    config = llm_config if llm_config is not None else LLMConfig.from_env()
    use_llm = (not offline) and config.is_configured
    client = LLMClient(config) if use_llm else None

    history = _load_history(history_file)
    history.setdefault("runs", {}).setdefault(date_str, {})

    v2_dir = output_dir / "v2"
    v2_dir.mkdir(parents=True, exist_ok=True)

    # Preserve existing manifest entries if running a subset of levels
    manifest_path = v2_dir / "manifest.json"
    existing_levels: Dict[str, Any] = {}
    if manifest_path.exists():
        try:
            old_m = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(old_m.get("levels"), dict):
                existing_levels = dict(old_m["levels"])
        except Exception:
            existing_levels = {}

    summary_report: Dict[str, Any] = {
        "batch_id": batch_id,
        "date": date_str,
        "llm_enabled": use_llm,
        "llm_model": config.model if use_llm else "offline-evergreen",
        "levels": {},
    }

    for level_key in levels:
        if level_key not in DIFFICULTY_SPECS:
            continue
        spec = DIFFICULTY_SPECS[level_key]
        base_seed = _seed_from_date(date_str, level_key)
        all_candidates: List[Dict[str, Any]] = []
        llm_status: Dict[str, Any] = {"status": "skipped_offline" if offline else "skipped_no_endpoint"}

        # 1. Synthesize fresh daily Python script with Azure-container LLM
        if use_llm and client is not None:
            recent = _recent_archetypes(history, level_key)
            source, report = synthesize_daily_script(
                client=client,
                config=config,
                spec=spec,
                run_date=date_str,
                recent_archetypes=recent,
                engine_root=engine_root,
                base_seed=base_seed,
            )
            llm_status = report
            if source:
                target_script = scripts_dir / date_str / f"{level_key}.py"
                target_script.parent.mkdir(parents=True, exist_ok=True)
                target_script.write_text(source, encoding="utf-8")
                fresh_qs = execute_script_for_batch(
                    source,
                    spec,
                    engine_root,
                    target_count=max(80, count_per_level // 2),
                    base_seed=base_seed + 11,
                )
                for q in fresh_qs:
                    q["source"] = f"llm:{date_str}"
                all_candidates.extend(fresh_qs)
                history["runs"][date_str][level_key] = {
                    "status": "accepted",
                    "generators": report.get("generators", []),
                    "fresh_count": len(fresh_qs),
                }
            else:
                history["runs"][date_str][level_key] = {
                    "status": report.get("status", "failed"),
                    "errors": report.get("errors", [])[:3],
                }

        # 2. Mix in recent verified LLM scripts (rolling 7-day freshness pool)
        recent_scripts = _load_recent_scripts(scripts_dir, level_key, date_str, max_days=7)
        if recent_scripts:
            per_recent = max(12, count_per_level // (3 * len(recent_scripts)))
            for s_date, s_code in recent_scripts:
                r_qs = execute_script_for_batch(
                    s_code,
                    spec,
                    engine_root,
                    target_count=per_recent,
                    base_seed=base_seed + _seed_from_date(s_date, level_key) % 10000,
                )
                for q in r_qs:
                    q["source"] = f"llm:{s_date}"
                all_candidates.extend(r_qs)

        # 3. Always include curated evergreen generators for guaranteed volume & reliability
        evergreen_qs = _harvest_evergreen(spec, count_per_level * 2, base_seed + 97)
        for q in evergreen_qs:
            q["source"] = "evergreen"
        all_candidates.extend(evergreen_qs)

        # 4. Deduplicate and topic-balance
        final_questions = _select_balanced_unique(
            all_candidates, level_key, count_per_level, base_seed + 211
        )
        # Strip internal 'source' tag only if desired — keep it for observability!
        pack = {
            "schema_version": SCHEMA_VERSION,
            "batch_id": batch_id,
            "date": date_str,
            "difficulty": level_key,
            "display_name": spec.display_name,
            "count": len(final_questions),
            "questions": final_questions,
        }
        pack_bytes = (json.dumps(pack, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        pack_path = v2_dir / f"{level_key}_questions.json"
        pack_path.write_bytes(pack_bytes)
        sha256 = hashlib.sha256(pack_bytes).hexdigest()

        topics = sorted({q["topic"] for q in final_questions})
        llm_q_count = sum(1 for q in final_questions if str(q.get("source", "")).startswith("llm:"))

        existing_levels[level_key] = {
            "path": f"v2/{level_key}_questions.json",
            "count": len(final_questions),
            "llm_questions": llm_q_count,
            "evergreen_questions": len(final_questions) - llm_q_count,
            "topics": topics,
            "sha256": sha256,
        }

        # 5. Backward-compatible v1 JSON for existing Play Store v1.0.5 installs
        if level_key in ("hard", "expert"):
            legacy_items = [
                {
                    "Question": q["question"],
                    "Answer": q["options"][q["correct_index"]],
                    "Type": q["topic"],
                }
                for q in final_questions
            ]
            legacy_path = output_dir / f"{level_key}_questions.json"
            legacy_path.write_text(
                json.dumps(legacy_items, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

        summary_report["levels"][level_key] = {
            "count": len(final_questions),
            "llm_questions": llm_q_count,
            "llm_status": llm_status.get("status"),
            "topics": len(topics),
        }

    manifest = {
        "schema_version": SCHEMA_VERSION,
        "batch_id": batch_id,
        "generated_date": date_str,
        "generator": "bhajjoray-daily-engine",
        "levels": {k: existing_levels[k] for k in DIFFICULTIES if k in existing_levels},
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    _save_history(history_file, history)
    return summary_report
