
import asyncio
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from agent_framework import create_harness_agent
from agent_framework.foundry import FoundryChatClient
from agent_framework import (
    create_harness_agent,
    SkillsProvider
)


async def main():
    load_dotenv()

    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    deployment = os.getenv("FOUNDRY_MODEL")

    if not endpoint or not deployment:
        raise ValueError("Falta configuración de Foundry en .env")

    credential = AzureCliCredential()

    try:
        client = FoundryChatClient(
            project_endpoint=endpoint,
            model=deployment,
            credential=credential
        )

        harness = create_harness_agent(
            client=client,
            name="BankingHarnessAgent",

            agent_instructions="""
            Eres un agente especializado en evaluación financiera bancaria.

            Utiliza la Skill banking-financial-analysis cuando corresponda.

            Reglas:
            - No inventes información.
            - No apruebes ni rechaces créditos.
            - No consideres la capacidad nominal como dinero disponible.
            - Diferencia datos confirmados de interpretaciones.
            - No ofrezcas funcionalidades no implementadas.
            - Responde en español.
            """,

            skills_paths="./skills",

            # Permite aprobar las herramientas de lectura de Skills.
            auto_approval_rules=[
                SkillsProvider.read_only_tools_auto_approval_rule
            ],

            disable_web_search=True,
            disable_todo=True,
            disable_file_memory=True,
            disable_mode=True,

            # No desactivar el middleware de aprobación.
            disable_tool_auto_approval=False,

            loop_max_iterations=3
        )


        session = harness.create_session()

        print("\n===== BANKING HARNESS =====")

        response1 = await harness.run(
            """
            Utiliza la Skill banking-financial-analysis.

            Analiza este caso:
            - Ingresos mensuales: 6500 PEN.
            - Deudas mensuales: 1800 PEN.
            - Empleo: dependiente.
            - Antigüedad laboral: 48 meses.

            Presenta los datos, indicadores, interpretación
            y limitaciones del análisis.
            """,
            session=session
        )

        print("\nPRIMERA RESPUESTA:")
        print(response1.text)

        #response2 = await harness.run(
        #    "¿Qué información adicional necesitarías evaluar?",
        #    session=session
        #)

        #print("\nSEGUNDA RESPUESTA:")
        #print(response2.text)

        print("\n===== HARNESS FINALIZADO =====")

    finally:
        credential.close()


if __name__ == "__main__":
    asyncio.run(main())
