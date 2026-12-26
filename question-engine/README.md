# Bhajjoray Daily Question Engine ("The Heart")

A pure-Python 3.11+ (zero external dependencies) daily aptitude question generator designed to run in **GitHub Actions** inside your `ranamainak/aptitude` repository, powered by your **Bhajjoray Azure container LLM**.

## How It Works

1. **Dynamic Corpus (`engine/corpus.py`)**  
   Provides rich shared inputs across all generators: 70 culturally diverse names, 45+ cities, 50+ priced items, 20 venues, 30+ professions, 12 strictly non-overlapping emoji categories, consistent shape facts, 30+ visual associations, 30 verbal analogies, 25 semantic odd-one-out groups, and smart mistake-based distractor engines.
2. **Daily Azure Container LLM Synthesis (`engine/synthesizer.py`)**  
   Once per day, for **all 5 difficulty levels** (`kindergarten`, `easy`, `medium`, `hard`, `expert`), calls your Bhajjoray Azure container endpoint to write fresh, parameterized Python generator modules importing `engine.corpus`.
3. **3-Stage Verification Gate (`engine/sandbox.py`)**  
   - **AST security gate**: Allowlisted stdlib imports only (`math`, `random`, `fractions`, `decimal`, `itertools`, `datetime`, `string`, `collections`, `statistics`, `engine.corpus`); blocks `eval`/`exec`/`open`/`os`/`sys`/`__dunder__`.
   - **Isolated subprocess fuzzing**: Runs `python -I` across 40 seeds per generator with timeout protection; checks 0 exceptions, 4 strictly unique non-empty options, valid `correct_index`, UI character limits, no `NaN`/`None` leaks, and ≥60% question uniqueness.
   - **Self-repair + Optional LLM Judge**: Automatically feeds tracebacks or QA issues back to the LLM (up to 3 attempts total).
4. **Guaranteed Evergreen Core + Rolling Freshness (`engine/evergreen/` + `engine/pipeline.py`)**  
   Combines today's verified LLM scripts + up to 7 days of recent verified scripts + 48 curated evergreen generators, deduplicates by normalized question text, balances across topics, and outputs:
   - `v2/manifest.json`
   - `v2/{kindergarten,easy,medium,hard,expert}_questions.json`
   - Legacy `hard_questions.json` & `expert_questions.json` (so existing Play Store v1.0.5 installs keep working seamlessly).

## Local Usage

```bash
# Run unit tests
python -m unittest discover -s question-engine/tests -v

# Dry-run offline (no LLM call needed)
python question-engine/run_daily.py --offline --count 50 --output-dir question-engine/_out

# Run against your Bhajjoray Azure container LLM
export BHAJJORAY_LLM_BASE_URL="https://<your-container>.azurecontainerapps.io"
export BHAJJORAY_LLM_API_KEY="<your-key-if-required>"
export BHAJJORAY_LLM_MODEL="<your-model-name>"
export BHAJJORAY_LLM_API_TYPE="openai_compat"   # or "ollama" or "azure_openai"
python question-engine/run_daily.py --output-dir question-engine/_out
```

## Deploying to `ranamainak/aptitude` on GitHub

1. Copy both folders into the root of `ranamainak/aptitude`:
   - `question-engine/`
   - `.github/workflows/daily-question-engine.yml`
2. In GitHub → **Settings → Secrets and variables → Actions**, add:
   - `BHAJJORAY_LLM_BASE_URL` *(required)* — Base URL of your Bhajjoray Azure container (e.g., `https://xxx.azurecontainerapps.io` or ending in `/v1`).
   - `BHAJJORAY_LLM_API_KEY` *(optional)* — Bearer token or Azure API key if your container enforces auth.
   - `BHAJJORAY_LLM_MODEL` *(optional)* — Model/deployment name served by the container.
   - `BHAJJORAY_LLM_API_TYPE` *(optional)* — `openai_compat` (default), `ollama`, or `azure_openai`.
   - `BHAJJORAY_LLM_CUSTOM_HEADERS` *(optional)* — JSON object of extra headers if your container proxy expects any.
3. Run the **Daily Question Engine** workflow once manually from the **Actions** tab to generate the initial `v2/` packs. After that, it runs automatically every day at `02:00 UTC`.
