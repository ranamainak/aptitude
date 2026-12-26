"""AST safety gate and isolated subprocess fuzzing sandbox for generated Python scripts."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

from .config import DifficultySpec

ALLOWED_IMPORTS: Set[str] = {
    "math",
    "random",
    "fractions",
    "decimal",
    "itertools",
    "datetime",
    "string",
    "collections",
    "statistics",
    "engine",
    "engine.corpus",
}

FORBIDDEN_CALL_NAMES: Set[str] = {
    "eval",
    "exec",
    "compile",
    "open",
    "input",
    "__import__",
    "getattr",
    "setattr",
    "delattr",
    "globals",
    "locals",
    "vars",
    "breakpoint",
    "memoryview",
    "help",
}

REQUIRED_KEYS: Set[str] = {
    "topic",
    "subtopic",
    "question",
    "options",
    "correct_index",
    "explanation",
    "estimated_seconds",
}

BAD_STRINGS: Tuple[str, ...] = ("None", "NaN", "nan", "Infinity", "inf")


def validate_python_source(source: str) -> Tuple[bool, List[str]]:
    """Run static AST safety checks on LLM-generated generator code."""
    errors: List[str] = []
    if not source or not source.strip():
        return False, ["Source code is empty."]

    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return False, [f"SyntaxError at line {exc.lineno}: {exc.msg}"]

    has_generators_assign = False
    has_generate_def = False

    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "GENERATORS":
                    has_generators_assign = True
        elif isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == "GENERATORS":
                has_generators_assign = True
        elif isinstance(node, ast.FunctionDef) and node.name == "generate":
            has_generate_def = True

    if not has_generators_assign and not has_generate_def:
        errors.append("Module must define a top-level GENERATORS list or generate(rng) function.")

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mod = alias.name
                if mod not in ALLOWED_IMPORTS:
                    errors.append(f"Disallowed import: '{mod}'.")
        elif isinstance(node, ast.ImportFrom):
            if node.level != 0:
                errors.append("Relative imports are not allowed.")
            mod = node.module or ""
            if mod not in ALLOWED_IMPORTS:
                errors.append(f"Disallowed import-from: '{mod}'.")
        elif isinstance(node, ast.Name):
            if node.id in FORBIDDEN_CALL_NAMES:
                errors.append(f"Forbidden identifier used: '{node.id}'.")
            elif node.id.startswith("__") and node.id.endswith("__"):
                errors.append(f"Dunder name access is forbidden: '{node.id}'.")
        elif isinstance(node, ast.Attribute):
            if node.attr.startswith("__"):
                errors.append(f"Dunder attribute access is forbidden: '.{node.attr}'.")

    return len(errors) == 0, errors


def validate_question_dict(q: Any, spec: DifficultySpec) -> List[str]:
    """Validate a single question dict against the v2 schema and UI bounds."""
    errs: List[str] = []
    if not isinstance(q, dict):
        return [f"Question must be a dict, got {type(q).__name__}."]

    missing = REQUIRED_KEYS - set(q.keys())
    if missing:
        errs.append(f"Missing keys: {sorted(missing)}.")
        return errs

    for key in ("topic", "subtopic", "question", "explanation"):
        val = q.get(key)
        if not isinstance(val, str) or not val.strip():
            errs.append(f"Field '{key}' must be a non-empty string.")

    q_text = str(q.get("question", ""))
    if len(q_text) > spec.max_question_chars:
        errs.append(
            f"Question length {len(q_text)} exceeds limit {spec.max_question_chars}."
        )

    options = q.get("options")
    if not isinstance(options, list) or len(options) != 4:
        errs.append(f"'options' must be a list of length 4, got {options!r}.")
        return errs

    cleaned_opts: List[str] = []
    for idx, opt in enumerate(options):
        if not isinstance(opt, str) or not opt.strip():
            errs.append(f"Option {idx} must be a non-empty string.")
            continue
        opt_s = opt.strip()
        if len(opt_s) > spec.max_option_chars:
            errs.append(
                f"Option '{opt_s}' length {len(opt_s)} exceeds limit {spec.max_option_chars}."
            )
        if opt_s in BAD_STRINGS:
            errs.append(f"Option {idx} contains invalid literal '{opt_s}'.")
        cleaned_opts.append(opt_s)

    if len(set(cleaned_opts)) != 4:
        errs.append(f"Options must be 4 distinct values, got {options!r}.")

    ci = q.get("correct_index")
    if not isinstance(ci, int) or isinstance(ci, bool) or not (0 <= ci <= 3):
        errs.append(f"'correct_index' must be int in 0..3, got {ci!r}.")

    est = q.get("estimated_seconds")
    if not isinstance(est, int) or isinstance(est, bool) or est < 5 or est > 300:
        errs.append(f"'estimated_seconds' must be int in 5..300, got {est!r}.")

    return errs


_RUNNER_SCRIPT = r'''
import importlib.util
import json
import random
import sys
import traceback

engine_root = sys.argv[1]
script_path = sys.argv[2]
seeds = int(sys.argv[3])
mode = sys.argv[4]  # "fuzz" or "generate"
target_count = int(sys.argv[5])
base_seed = int(sys.argv[6])

if engine_root not in sys.path:
    sys.path.insert(0, engine_root)

spec = importlib.util.spec_from_file_location("candidate_gen", script_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

generators = getattr(module, "GENERATORS", None)
if generators is None:
    gen_fn = getattr(module, "generate", None)
    if callable(gen_fn):
        generators = [gen_fn]
    else:
        raise RuntimeError("No GENERATORS list or generate(rng) function found.")

if not isinstance(generators, (list, tuple)) or len(generators) == 0:
    raise RuntimeError("GENERATORS must be a non-empty list/tuple of callables.")

out = {"generators": [], "questions": []}

if mode == "fuzz":
    for g_idx, fn in enumerate(generators):
        name = getattr(fn, "__name__", f"gen_{g_idx}")
        entry = {"name": name, "items": [], "error": None}
        try:
            for s in range(seeds):
                rng = random.Random(base_seed + g_idx * 1009 + s * 37)
                entry["items"].append(fn(rng))
        except Exception:
            entry["error"] = traceback.format_exc(limit=4)
        out["generators"].append(entry)
else:
    rng = random.Random(base_seed)
    per_gen = max(1, (target_count + len(generators) - 1) // len(generators))
    for g_idx, fn in enumerate(generators):
        for i in range(per_gen):
            if len(out["questions"]) >= target_count:
                break
            try:
                out["questions"].append(fn(rng))
            except Exception:
                continue

print(json.dumps(out, ensure_ascii=False))
'''


def _run_isolated(
    source: str,
    engine_root: Path,
    mode: str,
    seeds: int,
    target_count: int,
    base_seed: int,
    timeout_sec: int,
) -> Tuple[bool, Dict[str, Any], str]:
    with tempfile.TemporaryDirectory(prefix="apt_gen_") as tmpdir:
        tmp = Path(tmpdir)
        script_path = tmp / "candidate.py"
        runner_path = tmp / "runner.py"
        script_path.write_text(source, encoding="utf-8")
        runner_path.write_text(_RUNNER_SCRIPT, encoding="utf-8")

        env = {
            "PYTHONIOENCODING": "utf-8",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PATH": os.environ.get("PATH", ""),
        }
        try:
            proc = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(runner_path),
                    str(engine_root.resolve()),
                    str(script_path),
                    str(seeds),
                    mode,
                    str(target_count),
                    str(base_seed),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_sec,
                env=env,
                cwd=tmpdir,
            )
        except subprocess.TimeoutExpired:
            return False, {}, f"Execution timed out after {timeout_sec}s (possible infinite loop)."

        if proc.returncode != 0:
            err_msg = (proc.stderr or proc.stdout or "Unknown subprocess failure").strip()
            return False, {}, err_msg[-1500:]

        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            return False, {}, f"Runner returned invalid JSON: {exc}. Raw: {proc.stdout[:400]}"

        return True, payload, ""


def fuzz_test_script(
    source: str,
    spec: DifficultySpec,
    engine_root: Path,
    *,
    seeds: int = 40,
    timeout_sec: int = 12,
    min_uniqueness_ratio: float = 0.6,
    base_seed: int = 20261226,
) -> Tuple[bool, Dict[str, Any], List[Dict[str, Any]]]:
    """Validate AST safety and fuzz-test every generator in an isolated subprocess."""
    ast_ok, ast_errors = validate_python_source(source)
    if not ast_ok:
        return False, {"stage": "ast", "errors": ast_errors}, []

    run_ok, payload, run_err = _run_isolated(
        source=source,
        engine_root=engine_root,
        mode="fuzz",
        seeds=seeds,
        target_count=0,
        base_seed=base_seed,
        timeout_sec=timeout_sec,
    )
    if not run_ok:
        return False, {"stage": "runtime", "errors": [run_err]}, []

    errors: List[str] = []
    samples: List[Dict[str, Any]] = []
    gen_summaries: List[Dict[str, Any]] = []

    for entry in payload.get("generators", []):
        name = entry.get("name", "unknown")
        if entry.get("error"):
            errors.append(f"Generator '{name}' raised:\n{entry['error']}")
            continue

        items = entry.get("items", [])
        if len(items) != seeds:
            errors.append(f"Generator '{name}' produced {len(items)} items, expected {seeds}.")
            continue

        unique_questions: Set[str] = set()
        gen_errs: List[str] = []
        for idx, q in enumerate(items):
            q_errs = validate_question_dict(q, spec)
            if q_errs:
                gen_errs.append(f"[{name} seed {idx}] " + "; ".join(q_errs))
                if len(gen_errs) >= 3:
                    break
            else:
                unique_questions.add(" ".join(q["question"].lower().split()))

        uniqueness = len(unique_questions) / max(1, len(items))
        if uniqueness < min_uniqueness_ratio:
            gen_errs.append(
                f"Generator '{name}' diversity too low: {len(unique_questions)}/{len(items)} "
                f"({uniqueness:.0%}, minimum {min_uniqueness_ratio:.0%})."
            )

        if gen_errs:
            errors.extend(gen_errs)
        else:
            samples.extend(items[:2])
            gen_summaries.append(
                {"name": name, "unique_ratio": round(uniqueness, 2), "topic": items[0]["topic"]}
            )

    ok = len(errors) == 0 and len(gen_summaries) > 0
    return (
        ok,
        {
            "stage": "fuzz" if not ok else "passed",
            "errors": errors,
            "generators": gen_summaries,
        },
        samples,
    )


def execute_script_for_batch(
    source: str,
    spec: DifficultySpec,
    engine_root: Path,
    *,
    target_count: int,
    base_seed: int,
    timeout_sec: int = 20,
) -> List[Dict[str, Any]]:
    """Run an already-validated script in isolation to harvest questions."""
    ast_ok, _ = validate_python_source(source)
    if not ast_ok:
        return []

    run_ok, payload, _ = _run_isolated(
        source=source,
        engine_root=engine_root,
        mode="generate",
        seeds=0,
        target_count=target_count,
        base_seed=base_seed,
        timeout_sec=timeout_sec,
    )
    if not run_ok:
        return []

    valid: List[Dict[str, Any]] = []
    for q in payload.get("questions", []):
        if not validate_question_dict(q, spec):
            valid.append(q)
    return valid
