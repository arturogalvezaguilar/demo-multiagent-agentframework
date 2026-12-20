from src.guardrails import redact_pii, validate_agent_response


def main():
    print("===== PRUEBA DE GUARDRAILS PII =====")

    test_input = (
        "Cliente: Carlos Demo, "
        "DNI: 12345678, "
        "correo: carlos.demo@example.com, "
        "telefono: 987654321"
    )

    result = redact_pii(test_input)

    print("\nENTRADA ORIGINAL:")
    print("[Dato de prueba con información sintética]")

    print("\nENTRADA PROTEGIDA:")
    print(result["sanitized_text"])

    print("\nTIPOS DETECTADOS:")
    print(result["detected_types"])

    assert result["pii_detected"] is True
    assert "12345678" not in result["sanitized_text"]
    assert "carlos.demo@example.com" not in result["sanitized_text"]
    assert "987654321" not in result["sanitized_text"]

    print("\nPRUEBA DE RESPUESTA DEL AGENTE:")

    unsafe_response = (
        "El cliente tiene DNI: 12345678 "
        "y correo carlos.demo@example.com"
    )

    output_result = validate_agent_response(unsafe_response)

    print("Respuesta segura:", output_result["safe"])
    print("Respuesta protegida:", output_result["sanitized_text"])

    assert output_result["safe"] is False
    assert "12345678" not in output_result["sanitized_text"]

    print("\nPRUEBA DE TEXTO SIN PII:")

    clean_result = redact_pii(
        "El ratio de endeudamiento calculado es 27.7%."
    )

    print("PII detectada:", clean_result["pii_detected"])

    assert clean_result["pii_detected"] is False

    print("\n===== TODAS LAS PRUEBAS PASARON =====")


if __name__ == "__main__":
    main()
