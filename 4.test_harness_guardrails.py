import asyncio
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from agent_framework import create_harness_agent, SkillsProvider
from agent_framework.foundry import FoundryChatClient

from src.guardrails import redact_pii, validate_agent_response


async def main():
    load_dotenv()

    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    deployment = os.getenv("FOUNDRY_MODEL")

    if not endpoint or not deployment:
        raise ValueError("Falta configuracion de Foundry en .env")

    credential = AzureCliCredential()

    try:
        client = FoundryChatClient(
            project_endpoint=endpoint,
            model=deployment,
            credential=credential
        )

        harness = create_harness_agent(
            client=client,
            name="BankingHarnessGuardrailsAgent",

            agent_instructions="""
            Eres un agente especializado en evaluacion financiera bancaria.

            Utiliza la Skill banking-financial-analysis cuando corresponda.

            Reglas:
            - No inventes informacion.
            - No apruebes ni rechaces creditos.
            - No consideres la capacidad nominal como dinero disponible.
            - Diferencia datos confirmados de interpretaciones.
            - No ofrezcas funcionalidades no implementadas.
            - Responde en espanol.
            """,

            skills_paths="./skills",

            auto_approval_rules=[
                SkillsProvider.read_only_tools_auto_approval_rule
            ],

            disable_web_search=True,
            disable_todo=True,
            disable_file_memory=True,
            disable_mode=True,
            disable_tool_auto_approval=False,
            loop_max_iterations=3
        )

        session = harness.create_session()

        print("\n===== BANKING HARNESS + GUARDRAILS =====")

        # 1. Solicitud con datos personales sinteticos.
        user_input = """
        Utiliza la Skill banking-financial-analysis.

        Analiza este cliente:
        - DNI: 12345678.
        - Correo: carlos.demo@example.com.
        - Telefono: 987654321.
        - Ingresos mensuales: 6500 PEN.
        - Deudas mensuales: 1800 PEN.
        - Empleo: dependiente.
        - Antiguedad laboral: 48 meses.

        Presenta los datos, indicadores, interpretacion
        y limitaciones del analisis.
        """

        # 2. Proteccion de entrada.
        input_result = redact_pii(user_input)

        print("\n--- PROTECCION DE ENTRADA ---")
        print("PII detectada:", input_result["pii_detected"])
        print("Tipos detectados:", input_result["detected_types"])

        if input_result["pii_detected"]:
            print("Se enviara al modelo el contenido redactado.")

        # 3. Enviar solamente el texto protegido al modelo.
        response = await harness.run(
            input_result["sanitized_text"],
            session=session
        )

        # 4. Proteccion de salida.
        output_result = validate_agent_response(response.text)

        print("\n--- PROTECCION DE SALIDA ---")
        print("Respuesta segura:", output_result["safe"])
        print("Tipos detectados:", output_result["detected_types"])

        print("\n--- RESPUESTA DEL AGENTE ---")

        if output_result["safe"]:
            print(response.text)
        else:
            print("ADVERTENCIA: Se detectaron datos personales en la respuesta.")
            print("Se muestra la respuesta redactada:")
            print(output_result["sanitized_text"])

        print("\n===== PRUEBA FINALIZADA =====")

    finally:
        credential.close()


if __name__ == "__main__":
    asyncio.run(main())
