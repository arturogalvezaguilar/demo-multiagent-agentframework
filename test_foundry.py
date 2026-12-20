
import asyncio
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient


async def main():

    load_dotenv()

    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    deployment = os.getenv("FOUNDRY_MODEL")

    if not endpoint or not deployment:
        raise ValueError("Falta configuración en .env")

    credential = AzureCliCredential()

    try:
        client = FoundryChatClient(
            project_endpoint=endpoint,
            model=deployment,
            credential=credential
        )

        agent = Agent(
            client=client,
            name="BankingExpressAgent",
            instructions=(
                "Eres un arquitecto de soluciones de IA bancaria. "
                "Responde en español y utiliza explicaciones técnicas."
            )
        )

        print("Conectando con Azure AI Foundry...")

        response = await agent.run(
            "Explica brevemente qué es una arquitectura Multi-Agent "
            "aplicada al sector bancario."
        )

        print("\nRESPUESTA DEL AGENTE:\n")
        print(response.text)

    finally:
        credential.close()


if __name__ == "__main__":
    asyncio.run(main())
