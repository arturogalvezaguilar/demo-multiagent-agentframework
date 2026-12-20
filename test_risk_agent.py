
import asyncio
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from agent_framework.foundry import FoundryChatClient
from src.agents.risk_agent import create_risk_agent


async def main():
    load_dotenv()

    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    deployment = os.getenv("FOUNDRY_MODEL")

    if not endpoint or not deployment:
        raise ValueError(
            "Faltan FOUNDRY_PROJECT_ENDPOINT o FOUNDRY_MODEL en .env"
        )

    credential = AzureCliCredential()

    try:
        client = FoundryChatClient(
            project_endpoint=endpoint,
            model=deployment,
            credential=credential
        )

        risk_agent = create_risk_agent(client)

        prompt = """
        Realiza un análisis preliminar de riesgo financiero
        con los siguientes datos ficticios:

        Cliente: Carlos Demo
        Ingresos mensuales: 6500 PEN
        Deudas mensuales: 1800 PEN
        Tipo de empleo: DEPENDENT
        Antigüedad laboral: 48 meses

        Calcula los indicadores financieros.
        Identifica factores favorables y factores de atención.
        Emite una conclusión de riesgo preliminar.

        No apruebes ni rechaces el crédito.
        """

        print("\n===== BANKING RISK AGENT =====")
        print("Enviando información al agente de riesgos...\n")

        response = await risk_agent.run(prompt)

        print("===== RESULTADO DEL ANÁLISIS =====\n")
        print(response.text)

    finally:
        credential.close()


if __name__ == "__main__":
    asyncio.run(main())
