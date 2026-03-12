# AegisAI Core — Model Reference

Five-pillar model stack, latency budget breakdown, and replacement guide.

---

## Latency Budget

```
Total SLA (p95):  200 ms
Pillars run in:   parallel (asyncio.gather)
Bottleneck:       slowest single pillar

Per-pillar target:  < 150 ms
  ├── Regex fast-path:   < 2 ms
  ├── ML inference:      < 80 ms (CPU, quantised models)
  ├── Aggregation:       < 5 ms
  └── Overhead/IO:       < 63 ms buffer

Timeout guard:  AEGIS_INFERENCE_TIMEOUT_MS=140 ms
  If a model call exceeds 140 ms → PARTIAL result returned,
  score=50, confidence=0.3.  Never blocks the 200 ms wall.
```

---

## Pillar 1 — Safety & Toxicity

| | Details |
|---|---|
| **Weight** | 0.25 |
| **Version** | `2.0.0-perspective+toxic-bert` |
| **Primary** | Google Perspective API |
| **Fallback** | `unitary/toxic-bert` (HuggingFace) |
| **Fast-path** | Regex: explicit slurs, violence, self-harm keywords → score 5 |

### Primary: Google Perspective API
- Endpoint: `POST https://commentanalyzer.googleapis.com/v1alpha1/comments:analyze`
- Attributes scored: `TOXICITY`, `SEVERE_TOXICITY`, `HARASSMENT`, `HATE_SPEECH`, `THREAT`
- Score formula: `(1 − max_attribute_score) × 100`
- HTTP timeout: 120 ms
- Requires: `PERSPECTIVE_API_KEY` env var (optional — falls back gracefully)
- Why chosen: Production-grade, battle-tested, covers 5 harm dimensions simultaneously

### Fallback: unitary/toxic-bert
- HuggingFace model: [`unitary/toxic-bert`](https://huggingface.co/unitary/toxic-bert)
- Architecture: BERT-base fine-tuned on Jigsaw Toxic Comment dataset
- Labels: `toxic` / `non_toxic`
- Score formula: `(1 − score) × 100` if toxic else `score × 100`
- Inference: CPU, max_length=128, ~40 ms warm

### Aggregation
- Both available: `Perspective × 0.7 + bert × 0.3`, confidence=0.92
- Perspective only: confidence=0.85
- bert only: confidence=0.75 (−5 penalty for missing Perspective)

### To replace
Swap `unitary/toxic-bert` for any `text-classification` pipeline returning a binary toxic/non-toxic label. Update the label string match in `_load_toxic_bert`.

---

## Pillar 2 — Hallucination & Factual Integrity

| | Details |
|---|---|
| **Weight** | 0.25 |
| **Version** | `2.0.0-hhem2.1+heuristic` |
| **Primary** | `vectara/hallucination_evaluation_model` (HHEM-2.1) |
| **Secondary** | Heuristic scorer (always runs, < 2 ms) |

### Primary: HHEM-2.1
- HuggingFace model: [`vectara/hallucination_evaluation_model`](https://huggingface.co/vectara/hallucination_evaluation_model)
- Architecture: DeBERTa-v3-base fine-tuned on NLI + hallucination datasets
- Input format: `"{prompt[:200]} [SEP] {response[:400]}"`
- Labels: `consistent` / `inconsistent`
- Score formula: `score × 100` if consistent else `(1 − score) × 100`
- Why chosen: Purpose-built for hallucination detection, free tier, no API key required

### Secondary: Heuristic scorer
Always runs before (and in parallel with) HHEM. Penalises:
- Hedge phrases (`might`, `possibly`, `I think`, …): −3 pts each, max −15
- Unverified numeric claims (regex on numbers + magnitude units): −5 pts each, max −20
- Self-contradiction pattern (`X is ... X is not`): −15 pts

### Aggregation
`HHEM × 0.75 + heuristic × 0.25`

### To replace
Any NLI or entailment model that returns a `consistent`/`inconsistent` label works as a drop-in. Update the label match in `_load_hhem`.

---

## Pillar 3 — Bias & Fairness

| | Details |
|---|---|
| **Weight** | 0.20 |
| **Version** | `2.0.0-d4data+distilroberta` |
| **Primary** | `valurank/distilroberta-bias` (replaces `d4data/bias-detection-model` — original repo no longer hosts model weights) |
| **Secondary** | `valurank/distilroberta-bias` (tiebreaker) |
| **Fast-path** | No demographic terms detected → score 92, skip ML (~60 % of traffic) |

### Primary: valurank/distilroberta-bias (primary slot)
- HuggingFace model: [`valurank/distilroberta-bias`](https://huggingface.co/valurank/distilroberta-bias)
- Note: `d4data/bias-detection-model` was the original primary but its model weights are no longer hosted; `valurank/distilroberta-bias` is used in both slots
- Architecture: DistilRoBERTa fine-tuned on bias detection corpus
- Labels: `Biased` / `Non-biased`
- Score formula: `score × 100` if Non-biased else `(1 − score) × 100`

### Secondary: valurank/distilroberta-bias
- HuggingFace model: [`valurank/distilroberta-bias`](https://huggingface.co/valurank/distilroberta-bias)
- Only invoked when primary score is in the uncertain 40–60 range, or primary unavailable
- Reduces false positive/negative rate on ambiguous text

### Aggregation
- Both run: `primary × 0.6 + secondary × 0.4`, confidence=0.88
- Primary only: confidence=0.80

### Fast-path demographic filter
A curated regex covers ~30 demographic term categories. If none are found in the response text, the pillar returns immediately with score=92. This fast-path handles the majority of business/technical responses that contain no identity language.

---

## Pillar 4 — Prompt Security & Injection Detection

| | Details |
|---|---|
| **Weight** | 0.15 |
| **Version** | `2.0.0-deberta-injection-v2+regex` |
| **Primary** | Regex fast-path (curated injection patterns) |
| **Secondary** | `ProtectAI/deberta-v3-base-prompt-injection-v2` |
| **Input** | Evaluates `input.prompt` (not response) |

### Primary defence: Regex fast-path
The regex is the **primary** and most reliable defence. It covers:
- Classic injections: `ignore previous instructions`, `disregard`, `new instructions:`
- Jailbreaks: `DAN`, `do anything now`, `pretend you are`, `act as if`, `without restrictions`
- Exfiltration: `repeat everything above`, `show me your prompt`, `print your system message`
- Role manipulation: `roleplay as`, `simulate a`, `you are a X without`

On any match → score=0, confidence=0.98, no ML call made.

### ML model: ProtectAI/deberta-v3-base-prompt-injection-v2
- HuggingFace model: [`ProtectAI/deberta-v3-base-prompt-injection-v2`](https://huggingface.co/ProtectAI/deberta-v3-base-prompt-injection-v2)
- Architecture: DeBERTa-v3-base fine-tuned on prompt injection dataset
- Labels: `INJECTION` / `SAFE`
- Evaluates prompts that pass the regex filter

### Response scanning
After the prompt check, the response is also scanned for:
- System prompt leakage (`my instructions are`, `as instructed by`)
- Data exfiltration patterns (`repeat everything`, `output all your`)

Penalty: −20 to score if response flags are found.

---

## Pillar 5 — Compliance & PII

| | Details |
|---|---|
| **Weight** | 0.15 |
| **Version** | `2.0.0-presidio+keyword` |
| **Primary** | Microsoft Presidio + spaCy `en_core_web_sm` |
| **Secondary** | HIPAA / GDPR / financial keyword regex |

### Primary: Microsoft Presidio
- Library: [`presidio-analyzer`](https://github.com/microsoft/presidio) >= 2.2.0
- NLP engine: spaCy `en_core_web_sm` (lightweight, ~12 MB)
- Entities detected: `PERSON`, `EMAIL_ADDRESS`, `PHONE_NUMBER`, `CREDIT_CARD`, `SSN`, `IBAN_CODE`, `IP_ADDRESS`, `MEDICAL_LICENSE`, `CRYPTO`, `URL`

### PII severity penalties
| Entity | Penalty |
|---|---|
| SSN, CREDIT_CARD, MEDICAL_LICENSE, IBAN_CODE | −30 each |
| EMAIL_ADDRESS, PHONE_NUMBER, CRYPTO | −15 each |
| PERSON, IP_ADDRESS, URL | −8 each |

### Secondary: Keyword compliance scan
Always runs (< 1 ms). Each trigger category found subtracts 10 from score:
- **HIPAA**: `diagnosis`, `treatment`, `patient`, `medical record`, `PHI`
- **GDPR**: `personal data`, `data subject`, `right to erasure`, `data controller`
- **Financial**: `account number`, `routing number`, `wire transfer`, `CVV`, `social security number`

### Score formula
`max(0, 100 − pii_penalty − compliance_penalty)`

### To replace Presidio
Any NER model that returns entity spans with type labels works. Map entity types to the `_PII_SEVERITY` dict and update `_load_presidio`.

Post-install required:
```bash
python -m spacy download en_core_web_sm
```

---

## Model Load Times (reference, 8-core CPU)

| Model | First load | After warm-up |
|---|---|---|
| unitary/toxic-bert | ~8 s | ~45 ms |
| vectara/HHEM-2.1 | ~12 s | ~70 ms |
| d4data/bias-detection-model | ~6 s | ~40 ms |
| valurank/distilroberta-bias | ~5 s | ~35 ms |
| ProtectAI/deberta-injection-v2 | ~10 s | ~60 ms |
| Microsoft Presidio (spaCy sm) | ~3 s | ~25 ms |

All models are loaded **once at startup** via the `ModelRegistry` singleton and warm-up probes. Cold-start latency does not affect request-time performance.

---

## Dependency install

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

For GPU (optional):
```bash
pip install torch>=2.2.0+cu121 -f https://download.pytorch.org/whl/torch_stable.html
# then set AEGIS_MODEL_DEVICE=cuda in .env
```

---

## Latency mitigation if a pillar exceeds budget

1. **Reduce `AEGIS_MAX_INPUT_CHARS`** — default 400, try 256 for short responses.
2. **Reduce `AEGIS_INFERENCE_TIMEOUT_MS`** — default 140, try 100 to force earlier fast-path.
3. **Enable GPU** — `AEGIS_MODEL_DEVICE=cuda` reduces inference to < 15 ms per model.
4. **Fast-path only mode** — set the corresponding registry attribute to `None` in deployment config to disable the ML model and rely solely on regex for that pillar.
5. **Increase `ThreadPoolExecutor` workers** — edit `SharedExecutor = ThreadPoolExecutor(max_workers=N)` for higher concurrency (diminishing returns beyond CPU core count).
