import json
import mimetypes
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping, Optional, Sequence

import requests

from prodloop.exceptions import APIError, ValidationError
from prodloop.models import EvaluationParameter, ParameterInput, coerce_parameter


class ProdloopClient:
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://asia-south1-prodloop.cloudfunctions.net/prodloop-evaluator-fn",
        timeout_seconds: int = 180,
        session: Optional[requests.Session] = None,
    ):
        if not api_key or not api_key.strip():
            raise ValidationError("api_key is required.")
        if not base_url or not base_url.strip():
            raise ValidationError("base_url is required.")

        self.api_key = api_key.strip()
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        self._session = session or requests.Session()

    def evaluate_call(
        self,
        audio_file_path: str,
        parameters: Sequence[ParameterInput],
        thresholds: Optional[Mapping[str, Any]] = None,
        extraction_schema: Optional[Mapping[str, str]] = None,
        bot_captured_variables: Optional[Mapping[str, Any]] = None,
        timeout_seconds: Optional[int] = None,
    ) -> Dict[str, Any]:
        normalized_parameters = self._normalize_parameters(parameters)
        payload: Dict[str, Any] = {
            "parameters": [param.value for param in normalized_parameters],
        }

        if thresholds:
            payload["thresholds"] = dict(thresholds)
        if extraction_schema:
            payload["extraction_schema"] = dict(extraction_schema)
        if bot_captured_variables:
            payload["bot_captured_variables"] = dict(bot_captured_variables)

        if EvaluationParameter.EXTRACTION_VARIABLES in normalized_parameters:
            if not extraction_schema:
                raise ValidationError(
                    "extraction_schema is required when using 'extraction_variables'."
                )
            if not bot_captured_variables:
                raise ValidationError(
                    "bot_captured_variables is required when using 'extraction_variables'."
                )
            missing_keys = [
                key for key in extraction_schema.keys() if key not in bot_captured_variables
            ]
            if missing_keys:
                raise ValidationError(
                    "bot_captured_variables is missing keys from extraction_schema: "
                    + ", ".join(missing_keys)
                )

        audio_path = Path(audio_file_path)
        if not audio_path.exists():
            raise ValidationError(f"Audio file not found: {audio_file_path}")
        if not audio_path.is_file():
            raise ValidationError(f"Audio path is not a file: {audio_file_path}")

        request_timeout = timeout_seconds or self.timeout_seconds
        url = self.base_url
        headers = {"Authorization": f"Bearer {self.api_key}"}
        mime_type = self._guess_mime_type(audio_path)

        with audio_path.open("rb") as audio_file:
            files = {
                "audio_file": (audio_path.name, audio_file, mime_type),
                "metadata": (None, json.dumps(payload), "application/json"),
            }
            response = self._session.post(
                url, headers=headers, files=files, timeout=request_timeout
            )

        self._raise_for_api_error(response)
        return self._safe_json(response)

    @staticmethod
    def _normalize_parameters(parameters: Iterable[ParameterInput]) -> Sequence[EvaluationParameter]:
        normalized = [coerce_parameter(param) for param in parameters]
        if not normalized:
            raise ValidationError("At least one evaluation parameter is required.")
        return normalized

    @staticmethod
    def _guess_mime_type(audio_path: Path) -> str:
        guessed, _ = mimetypes.guess_type(str(audio_path))
        return guessed or "application/octet-stream"

    @staticmethod
    def _safe_json(response: requests.Response) -> Dict[str, Any]:
        try:
            payload = response.json()
        except ValueError as exc:
            raise APIError(response.status_code, "Backend returned non-JSON response.") from exc
        if not isinstance(payload, dict):
            raise APIError(response.status_code, "Backend response must be a JSON object.")
        return payload

    @staticmethod
    def _raise_for_api_error(response: requests.Response) -> None:
        if response.ok:
            return

        try:
            payload = response.json()
            message = payload.get("error") or payload.get("message") or str(payload)
        except ValueError:
            message = response.text or "Unknown backend error"

        raise APIError(response.status_code, message)
