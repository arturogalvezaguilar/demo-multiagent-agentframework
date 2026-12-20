import re
from typing import Any


PII_PATTERNS = {
    "DNI": re.compile(
        r"(?i)\bDNI\s*[:#]?\s*\d{8}\b"
    ),
    "EMAIL": re.compile(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
    ),
    "TELEFONO": re.compile(
        r"(?<!\d)(?:\+51[\s-]?)?9\d{8}(?!\d)"
    ),
}


def redact_pii(text: str) -> dict[str, Any]:
    """
    Detecta y redacta datos personales antes de enviar
    información al modelo de IA.
    """

    if not isinstance(text, str):
        raise TypeError("El contenido debe ser texto.")

    sanitized_text = text
    detected_types = []

    replacements = {
        "DNI": "[DNI_REDACTADO]",
        "EMAIL": "[EMAIL_REDACTADO]",
        "TELEFONO": "[TELEFONO_REDACTADO]",
    }

    for pii_type, pattern in PII_PATTERNS.items():
        sanitized_text, count = pattern.subn(
            replacements[pii_type],
            sanitized_text
        )

        if count > 0:
            detected_types.append(pii_type)

    return {
        "sanitized_text": sanitized_text,
        "pii_detected": bool(detected_types),
        "detected_types": detected_types,
    }


def validate_agent_response(text: str) -> dict[str, Any]:
    """
    Comprueba que la respuesta del agente no exponga
    los patrones de PII contemplados por esta versión.
    """

    result = redact_pii(text)

    return {
        "safe": not result["pii_detected"],
        "sanitized_text": result["sanitized_text"],
        "detected_types": result["detected_types"],
    }
