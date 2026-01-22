"""Utilities for safe JSON serialization and data handling."""
import json
from typing import Any, Dict


class SafeJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder that handles special cases safely."""

    def default(self, obj):
        # Handle any objects that aren't serializable by default
        try:
            return super().default(obj)
        except TypeError:
            return str(obj)


def safe_json_dumps(data: Any, **kwargs) -> str:
    """Safely serialize data to JSON string."""
    return json.dumps(data, cls=SafeJSONEncoder, ensure_ascii=False, **kwargs)


def safe_json_loads(json_str: str) -> Any:
    """Safely deserialize JSON string."""
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        # Return the original string if it's not valid JSON
        return json_str


def redact_sensitive_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """Redact sensitive information from dictionaries for logging."""
    redacted = data.copy()

    # Redact secrets
    if 'secret' in redacted:
        redacted['secret'] = '*' * len(str(redacted['secret']))

    # Redact API keys
    if 'api_key' in redacted:
        redacted['api_key'] = '***REDACTED***'

    if 'authorization' in redacted:
        redacted['authorization'] = '***REDACTED***'

    return redacted


def format_agent_response_for_logging(response: Any) -> str:
    """Format agent response for logging (with sensitive data redaction)."""
    if hasattr(response, 'model_dump'):
        # Pydantic model
        data = response.model_dump()
    elif isinstance(response, dict):
        data = response
    else:
        data = {'response': str(response)}

    redacted = redact_sensitive_data(data)
    return safe_json_dumps(redacted, indent=2)