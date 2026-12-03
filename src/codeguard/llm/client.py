import os

from langchain_ollama import ChatOllama


def get_llm(
    model_name: str | None = None,
    temperature: float = 0.0
) -> ChatOllama:

    return ChatOllama(
        model=model_name or os.getenv(
            "OLLAMA_MODEL",
            "qwen3:4b-instruct"
        ),
        temperature=temperature,
        base_url=os.getenv(
            "OLLAMA_BASE_URL",
            "http://127.0.0.1:11434"
        ),
        num_ctx=4096,
        num_predict=1024
    )