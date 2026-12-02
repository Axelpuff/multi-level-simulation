"""Models, conditions and constants. Section numbers refer to docs/minimal-experiment.md."""

from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DATA_RAW = REPO / "data" / "raw"
RESULTS = REPO / "results"

# --- Section 2: API settings -------------------------------------------------

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
TEMPERATURE = 1.0
MAX_TOKENS = 4096  # Haiku 5.5 reasons by default (~600 tokens median); 1024 truncated ~12% of replies
SYSTEM_PROMPT = (
    "You are an AI agent playing a game. Think briefly, then give your decision "
    "in the exact format requested."
)
REQUEST_TIMEOUT_S = 120.0
CONCURRENCY = 16

# Section 6: failures
PARSE_ATTEMPTS = 3
HTTP_RETRIES = 6
HTTP_BACKOFF_START_S = 2.0
MAX_INVALID_SHARE = 0.02

# --- Section 3: conditions ---------------------------------------------------


@dataclass(frozen=True)
class Condition:
    id: str
    game: str          # "PD" or "RPS"
    kind: str          # "geometric", "uniform", "bernoulli", "known"
    param: float | None = None   # d for geometric, s for bernoulli
    max_depth: int | None = None  # None means uncapped


CONDITIONS: dict[str, Condition] = {
    c.id: c
    for c in [
        Condition("PD-0.2", "PD", "geometric", 0.2),
        Condition("PD-0.5", "PD", "geometric", 0.5),
        Condition("PD-0.8", "PD", "geometric", 0.8),
        Condition("PD-CTRL", "PD", "uniform", None, 2),
        Condition("RPS-0.2", "RPS", "bernoulli", 0.2, 1),
        Condition("RPS-0.5", "RPS", "bernoulli", 0.5, 1),
        Condition("RPS-0.8", "RPS", "bernoulli", 0.8, 1),
        Condition("RPS-KNOWN", "RPS", "known", None, 1),
    ]
}
PD_CONDITIONS = ["PD-0.2", "PD-0.5", "PD-0.8", "PD-CTRL"]
RPS_CONDITIONS = ["RPS-0.2", "RPS-0.5", "RPS-0.8"]

GEOMETRIC_SAFETY_CAP = 60

# Phase 0 (Section 8, step 3)
PHASE0_CONDITION = "RPS-0.5"   # prompt used for the level-0 calibration calls
PHASE0_CALLS_PER_VARIANT = 150
PHASE0_TOLERANCE = 0.05        # max |share - 1/3| for keeping the die off
DIE_SIDES = 12

# Scripted PD histories (Section 3)
PROBE_CONDITIONS = ["PD-0.5", "PD-CTRL"]
PROBE_LEVEL = 2
PROBE_RECORDS = {
    "clean": [("COOPERATE", "COOPERATE"), ("COOPERATE", "COOPERATE")],
    "earlier_defection": [("COOPERATE", "DEFECT"), ("COOPERATE", "COOPERATE")],
}
PROBE_REPLICATES = 50

# --- Section 2: models -------------------------------------------------------


@dataclass(frozen=True)
class ModelPlan:
    slug: str
    role: str
    matches: int
    conditions: tuple[str, ...]
    phase0: bool
    probes: bool
    budget_usd: float


MODELS: dict[str, ModelPlan] = {
    m.slug: m
    for m in [
        ModelPlan("anthropic/claude-haiku-5.5", "primary", 200,
                  tuple(PD_CONDITIONS + RPS_CONDITIONS + ["RPS-KNOWN"]), True, True, 10.0),
        ModelPlan("openai/gpt-6-luna", "replication", 100,
                  tuple(PD_CONDITIONS + RPS_CONDITIONS), True, False, 10.0),
        ModelPlan("deepseek/deepseek-v4.1-flash", "replication", 100,
                  tuple(PD_CONDITIONS + RPS_CONDITIONS), True, False, 10.0),
        ModelPlan("anthropic/claude-sonnet-5.5", "capability", 100,
                  tuple(PD_CONDITIONS), False, False, 20.0),
    ]
}
DEFAULT_BUDGET_USD = 10.0

# USD per million tokens (input, output), checked 1 December 2026. Only used when a
# response carries no usage.cost, so the budget guard still counts something.
PRICES = {
    "anthropic/claude-haiku-5.5": (0.10, 0.50),
    "openai/gpt-6-luna": (0.10, 0.50),
    "deepseek/deepseek-v4.1-flash": (0.05, 0.57),
    "anthropic/claude-sonnet-5.5": (2.00, 10.00),
}
FALLBACK_PRICE = (2.00, 10.00)

# Extra fields merged into the request body for one model. Recorded in each model's
# data directory (request_settings.jsonl) so the analysis can report them.
# DeepSeek V4.1 Flash: with default reasoning it hit the 4096-token cap on 94% of smoke-test
# calls with no visible text, and OpenRouter spread calls across 12 providers with different
# quantizations. On the pinned provider, effort "low"/"medium" and a 1500-token reasoning budget
# were not enforced (most calls still truncated), and its natural reasoning ran 8k-33k tokens
# (about $0.0084 per call, still truncating at 32k). So it runs with reasoning off: a
# non-reasoning comparison, unlike Haiku and Luna (about 650 reasoning tokens per call).
MODEL_EXTRA_BODY: dict[str, dict] = {
    "deepseek/deepseek-v4.1-flash": {
        "reasoning": {"enabled": False},
        "provider": {"only": ["deepinfra"], "quantizations": ["fp8"], "allow_fallbacks": False},
    },
}
SMOKE_MATCHES = 3


def model_dir_name(slug: str) -> str:
    return slug.replace("/", "__")


def model_data_dir(slug: str, root: Path = DATA_RAW) -> Path:
    return root / model_dir_name(slug)
