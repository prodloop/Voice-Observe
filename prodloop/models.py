from enum import Enum
from typing import Union


class EvaluationParameter(str, Enum):
    E2E_RESPONSE_TIME = "e2e_response_time"
    TURN_BY_TURN_LATENCY = "turn_by_turn_latency"
    HALLUCINATION = "hallucination"
    EXTRACTION_VARIABLES = "extraction_variables"
    INTERRUPTION_BEHAVIOR = "interruption_behavior"


ParameterInput = Union[EvaluationParameter, str]

SUPPORTED_PARAMETERS = tuple(param.value for param in EvaluationParameter)


def coerce_parameter(value: ParameterInput) -> EvaluationParameter:
    if isinstance(value, EvaluationParameter):
        return value

    normalized = str(value).strip().lower()
    for parameter in EvaluationParameter:
        if parameter.value == normalized:
            return parameter

    raise ValueError(
        f"Unsupported parameter '{value}'. Supported values: {', '.join(SUPPORTED_PARAMETERS)}."
    )
