# Getting Started

## Prerequisites

- Python 3.9+
- valid Prodloop API key
- local audio file (`.mp3`, `.wav`, `.webm`, etc.) for call evaluation
- `litellm` provider credentials when running local `user_orchestrated` bot simulations

## Install

```bash
pip install prodloop-observability-sdk
```

## First Request

```python
from prodloop import ProdloopClient, EvaluationParameter

client = ProdloopClient(api_key="sk_live_...")

response = client.evaluate_call(
    audio_file_path="sample_call.mp3",
    parameters=[
        EvaluationParameter.E2E_RESPONSE_TIME,
        EvaluationParameter.HALLUCINATION,
    ],
    thresholds={"e2e_response_time_max_ms": 800},
)

print(response)
```

For extraction validation use:

```python
response = client.evaluate_call(
    audio_file_path="sample_call.mp3",
    parameters=[EvaluationParameter.EXTRACTION_VARIABLES],
    extraction_schema={"customer_name": "string"},
    bot_captured_variables={"customer_name": "ram"},
)
```


## First Prompt Simulation

```python
from prodloop import EvaluationParameter, ProdloopClient, SimulationMode, plugins

client = ProdloopClient(api_key="sk_live_...")

start = client.simulate_prompt(
    simulation_mode=SimulationMode.SELF_SIMULATION,
    prompt="You are a concise support bot. Do not invent policy details.",
    parameters=[EvaluationParameter.HALLUCINATION],
    bot_llm=plugins.LiteLLM(model="vertex_ai/gemini-2.5-pro"),
    max_turns=5,
)

print(start["chat_id"])
```

`self_simulation` returns a `chat_id` immediately. Poll with `client.get_simulation(chat_id)` until `status` is `completed` or `failed`.
