# API Reference

## Client

::: prodloop.client.ProdloopClient

## Models

::: prodloop.models.EvaluationParameter

::: prodloop.models.coerce_parameter

## Exceptions

::: prodloop.exceptions.ProdloopError

::: prodloop.exceptions.ValidationError

::: prodloop.exceptions.APIError


## Prompt Simulation API

### `ProdloopClient.simulate_prompt(...)`

Starts a prompt simulation.

Important arguments:

- `simulation_mode`: `SimulationMode.SELF_SIMULATION` or `SimulationMode.USER_ORCHESTRATED`.
- `prompt`: bot prompt under test.
- `parameters`: exactly one `EvaluationParameter` per request.
- `bot_llm`: required for `self_simulation`; use `plugins.LiteLLM(...)`.
- `bot_turn_handler`: required for `user_orchestrated`; use `plugins.LiteLLMBot(...)` or any callable that returns bot text.
- `max_turns`: integer from `1` to `10`.
- `scenario`: optional tester scenario guidance.

### `ProdloopClient.get_simulation(chat_id)`

Polls a simulation created by `self_simulation` and returns the current status, turns, transcript, and final result when complete.

### `plugins.LiteLLM`

Generic model connector for `self_simulation`.

```python
plugins.LiteLLM(
    model="vertex_ai/gemini-2.5-pro",
    temperature=0.2,
    max_tokens=512,
    timeout_seconds=60,
)
```

### `plugins.LiteLLMBot`

Callable local bot handler for `user_orchestrated`.

```python
bot = plugins.LiteLLMBot(
    model="azure/<deployment-name>",
    system_prompt="You are a support bot.",
    options={"temperature": 0.2},
)
```


### `ProdloopClient.get_simulation_parameters()`

Returns currently enabled simulation parameter keys from the backend runtime config.

```python
params = client.get_simulation_parameters()
# {"version": "2026-05-07", "parameters": [{"key": "hallucination"}]}
```

The endpoint returns public parameter keys only. Internal execution type, such as deterministic metric vs LLM-judged, is intentionally not exposed to SDK users.

For prompt simulation, `turn_by_turn_latency` is emitted in every final result automatically, even if the selected parameter is different. It is the only timing parameter exposed for prompt simulation.


### `ProdloopClient.get_credit_balance()`

Returns API-key credit/account status without creating a billable evaluation.

```python
balance = client.get_credit_balance()
print(balance["credits_remaining"])
```

### `ProdloopClient.get_credits_remaining()`

Alias for `get_credit_balance()`.
