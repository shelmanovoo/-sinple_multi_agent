# AI Agent с мониторингом в Langfuse

Простой мультиагентный AI на Python с автоматическим трейсингом в [Langfuse](https://langfuse.com/).

## Что внутри

- **OpenAI Agents SDK** — фреймворк для агентов с tools и handoff
- **Langfuse** — observability: трейсы, латентность, стоимость, использование инструментов
- **OpenInference** — автоматическое инструментирование агентов для OTel/Langfuse

## Установка

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Настройка

1. Скопируй `.env.example` в `.env`:
   ```bash
   cp .env.example .env
   ```

2. Заполни ключи в `.env`:
   - **Langfuse**: [cloud.langfuse.com](https://cloud.langfuse.com) → Project Settings → API Keys
   - **Ollama**: по умолчанию `http://localhost:11434/v1`, модель `vikhr-llama3.1-8b-instruct-r-21-09-24.Q4_K_M:latest`

## Запуск

```bash
# Используй Python из venv (если conda — он не видит пакеты из .venv)
.venv/bin/python agent.py
# или
source .venv/bin/activate && python agent.py
```

## Ограничение модели vikhr-llama3.1

Модель не поддерживает **tools** и **handoffs** (function calling). Поэтому используется один агент без инструментов. Для multi-agent с tools нужна модель с поддержкой function calling (например, `llama3.1` с tool support или OpenAI).

## Langfuse

После запуска трейсы появятся в дашборде Langfuse. Там видно:

- вызовы LLM (промпты, ответы, токены, стоимость)
- вызовы инструментов (аргументы, результаты)
- handoff между агентами
- латентность и ошибки

## Отладка

Если трейсы не появляются:

```bash
export LANGFUSE_DEBUG="True"
python agent.py
```

Проверь логи и ключи в `.env`.
