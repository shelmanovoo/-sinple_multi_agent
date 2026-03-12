"""
AI Agent с мониторингом в Langfuse.

Использует OpenAI Agents SDK + OpenInference для автоматического
трейсинга вызовов LLM, инструментов и handoff'ов в Langfuse.
"""

import asyncio
import os

from openai import AsyncOpenAI
from agents import (
    Agent,
    Runner,
    set_default_openai_api,
    set_default_openai_client,
)
from dotenv import load_dotenv
from langfuse import get_client
from openinference.instrumentation.openai_agents import OpenAIAgentsInstrumentor

# Загружаем переменные окружения из .env
load_dotenv()

# --- Ollama: OpenAI-совместимый API ---
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
OLLAMA_MODEL = os.getenv(
    "OLLAMA_MODEL",
    "vikhr-llama3.1-8b-instruct-r-21-09-24.Q4_K_M:latest",
)

ollama_client = AsyncOpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key=os.getenv("OLLAMA_API_KEY", "ollama"),  # Ollama игнорирует ключ
)
set_default_openai_client(client=ollama_client, use_for_tracing=False)
set_default_openai_api("chat_completions")  # Ollama использует Chat Completions

# --- Инициализация Langfuse и инструментирования ---
# Важно: Langfuse должен быть инициализирован ДО instrument(),
# чтобы его SpanProcessor перехватывал OTel spans от агента

OpenAIAgentsInstrumentor().instrument()

langfuse = get_client()


def check_langfuse_connection() -> bool:
    """Проверка подключения к Langfuse."""
    if langfuse.auth_check():
        print("✓ Langfuse: подключение успешно")
        return True
    print("✗ Langfuse: ошибка аутентификации. Проверьте LANGFUSE_PUBLIC_KEY и LANGFUSE_SECRET_KEY")
    return False


# --- Агент ---
# Модель vikhr-llama3.1 не поддерживает tools и handoffs (function calling),
# поэтому используем один агент без инструментов.

agent = Agent(
    name="Assistant",
    instructions="""Ты — полезный AI-ассистент. Отвечай на русском языке.
На вопросы о погоде отвечай кратко (можно придумать).
На математические вопросы — вычисли и дай ответ.
Если просят шутку — расскажи короткую шутку.
Будь кратким и дружелюбным.""",
    model=OLLAMA_MODEL,
)


async def run_agent(user_input: str, target_agent: Agent | None = None) -> str:
    """
    Запускает агента с заданным вводом.
    Оборачивает вызов в Langfuse span с явным input/output (OpenInference
    не всегда передаёт их в Langfuse для Ollama/Chat Completions).
    """
    target = target_agent or agent
    with langfuse.start_as_current_observation(
        as_type="agent",
        name="agent-run",
        input={"user_input": user_input},
    ) as span:
        result = await Runner.run(target, input=user_input)
        span.update(output={"final_output": result.final_output})
        return result.final_output


async def main():
    """Демо-запуск агента."""
    if not check_langfuse_connection():
        return

    print("\n--- Демо AI Agent с Langfuse ---\n")

    # Пример 1: вопрос о погоде (пойдёт в Assistant)
    print("1. Вопрос о погоде:")
    out1 = await run_agent("Какая погода в Москве?")
    print(f"   Ответ: {out1}\n")

    # Пример 2: вычисление (пойдёт в Assistant)
    print("2. Вычисление:")
    out2 = await run_agent("Сколько будет 15 * 7 + 3?")
    print(f"   Ответ: {out2}\n")

    # Пример 3: шутка (пойдёт в JokeAgent)
    print("3. Запрос шутки:")
    out3 = await run_agent("Расскажи шутку про программистов")
    print(f"   Ответ: {out3}\n")

    # Flush для короткоживущих приложений — убедиться, что все трейсы отправлены
    langfuse.flush()
    print("Трейсы отправлены в Langfuse. Проверь дашборд: https://cloud.langfuse.com")


if __name__ == "__main__":
    asyncio.run(main())
