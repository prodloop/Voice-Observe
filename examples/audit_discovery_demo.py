"""Audit discovery using the installed Prodloop SDK.

Set POST_CALL_PROMPT_FILE, AUDIT_DISCOVERY_PARAMETER, and bot model settings
in examples/.env first. Audit discovery runs one selected prompt-risk parameter
through planned backend scenarios and returns passed/failed scenario evidence.
"""
import json
import os
import time
from pathlib import Path
from typing import Any

from prodloop import ProdloopClient, plugins


ENV_PATH = Path(__file__).with_name(".env")


def _load_env() -> None:
    try:
        from dotenv import load_dotenv
    except Exception:
        return
    load_dotenv(dotenv_path=ENV_PATH, override=False)


def _required_path(env_name: str) -> Path:
    raw_value = os.getenv(env_name, "").strip()
    if not raw_value:
        raise RuntimeError(f"Set {env_name} in {ENV_PATH}.")
    path = Path(raw_value)
    if not path.exists():
        raise RuntimeError(f"{env_name} path not found: {path}")
    return path


def _int_env(name: str, default: int) -> int:
    raw_value = os.getenv(name, "").strip()
    return int(raw_value) if raw_value else default


def _safe_bot_payload(client: ProdloopClient, model: str, max_tokens: int) -> dict[str, Any]:
    bot_llm = plugins.LiteLLM(
        model=model,
        temperature=0.2,
        max_tokens=max_tokens,
    )
    return client._self_simulation_bot_payload(bot_llm.to_payload())  # noqa: SLF001


def main() -> None:
    _load_env()
    api_key = os.getenv("PRODLOOP_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(f"Set PRODLOOP_API_KEY in {ENV_PATH}.")

    client = ProdloopClient(api_key=api_key, timeout_seconds=1800)
    prompt_path = _required_path("POST_CALL_PROMPT_FILE")
    parameter = os.getenv("AUDIT_DISCOVERY_PARAMETER", "section_sequencing").strip()
    bot_model = os.getenv("AUDIT_DISCOVERY_BOT_MODEL", "azure/<deployment-name>").strip()
    max_scenarios = _int_env("AUDIT_DISCOVERY_MAX_SCENARIOS", 1)
    max_turns = _int_env("AUDIT_DISCOVERY_MAX_TURNS", 6)

    start = client._post_json(  # noqa: SLF001
        "/simulate/start",
        {
            "simulation_mode": "audit_discovery",
            "prompt": prompt_path.read_text(encoding="utf-8"),
            "parameters": [parameter],
            "bot_llm": _safe_bot_payload(client, bot_model, max_tokens=700),
            "max_turns": max_turns,
            "adaptive_max_conversations": max_scenarios,
            "scenario": "Audit discovery smoke test for the selected parameter.",
        },
        None,
    )
    chat_id = start["chat_id"]
    print("chat_id:", chat_id, flush=True)

    while True:
        result = client.get_simulation(chat_id)
        print(
            "status=",
            result.get("status"),
            "turns=",
            len(result.get("turns") or []),
            flush=True,
        )
        if result.get("status") in {"completed", "failed"}:
            print(json.dumps(result, indent=2, ensure_ascii=False), flush=True)
            return
        time.sleep(5)


if __name__ == "__main__":
    main()
