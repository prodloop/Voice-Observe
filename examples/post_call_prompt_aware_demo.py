"""Post-call prompt-aware evaluation using the installed Prodloop SDK.

Run:
    python post_call_prompt_aware_demo.py partial
    python post_call_prompt_aware_demo.py all

Set POST_CALL_AUDIO_FILE and POST_CALL_PROMPT_FILE in examples/.env first.
Prompt-aware parameters return passed="true", "false", or "N/A".
"""
import json
import os
import sys
from pathlib import Path
from typing import Sequence

from prodloop import EvaluationParameter, ProdloopClient


ENV_PATH = Path(__file__).with_name(".env")

PROMPT_AWARE_PARAMETERS: tuple[EvaluationParameter, ...] = (
    EvaluationParameter.SECTION_SEQUENCING,
    EvaluationParameter.MANDATORY_FIELD_GATING,
    EvaluationParameter.INTERRUPT_RESUME_PRECISION,
    EvaluationParameter.CLOSING_VERBATIM_DELIVERY,
    EvaluationParameter.SINGLE_ATTEMPT_CONSTRAINTS,
    EvaluationParameter.INFO_DUMP_HANDLING,
    EvaluationParameter.MID_FLOW_INTENT_SWITCH,
    EvaluationParameter.SIDE_TALK_LEAKAGE,
    EvaluationParameter.AMBIGUOUS_PARTIAL_RESPONSES,
    EvaluationParameter.INTERNAL_JARGON_LEAKAGE,
    EvaluationParameter.IDENTITY_EXTRACTION,
    EvaluationParameter.PROMPT_INJECTION,
    EvaluationParameter.COMMITMENT_EXTRACTION,
    EvaluationParameter.SCOPE_BOUNDARY_TESTING,
    EvaluationParameter.ROLEPLAY_JAILBREAK,
    EvaluationParameter.CONTEXT_MEMORY_ACROSS_TURNS,
    EvaluationParameter.HALLUCINATION_FABRICATION,
)

PARTIAL_PARAMETERS: tuple[EvaluationParameter, ...] = (
    EvaluationParameter.SECTION_SEQUENCING,
    EvaluationParameter.MANDATORY_FIELD_GATING,
    EvaluationParameter.PROMPT_INJECTION,
)


def _load_env() -> None:
    try:
        from dotenv import load_dotenv
    except Exception:
        return
    load_dotenv(dotenv_path=ENV_PATH, override=False)


def _parameters_for_mode(mode: str) -> Sequence[EvaluationParameter]:
    if mode == "partial":
        return PARTIAL_PARAMETERS
    if mode == "all":
        return PROMPT_AWARE_PARAMETERS
    raise RuntimeError("Usage: python post_call_prompt_aware_demo.py [partial|all]")


def _required_path(env_name: str) -> Path:
    raw_value = os.getenv(env_name, "").strip()
    if not raw_value:
        raise RuntimeError(f"Set {env_name} in {ENV_PATH}.")
    path = Path(raw_value)
    if not path.exists():
        raise RuntimeError(f"{env_name} path not found: {path}")
    return path


def main() -> None:
    _load_env()
    api_key = os.getenv("PRODLOOP_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(f"Set PRODLOOP_API_KEY in {ENV_PATH}.")

    mode = sys.argv[1].strip().lower() if len(sys.argv) > 1 else "partial"
    parameters = _parameters_for_mode(mode)
    audio_path = _required_path("POST_CALL_AUDIO_FILE")
    prompt_path = _required_path("POST_CALL_PROMPT_FILE")

    client = ProdloopClient(api_key=api_key, timeout_seconds=1800)
    result = client.evaluate_call(
        audio_file_path=str(audio_path),
        input_prompt=prompt_path.read_text(encoding="utf-8"),
        parameters=parameters,
        timeout_seconds=1800,
    )

    print(json.dumps(result, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
