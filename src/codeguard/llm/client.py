from langchain_ollama import ChatOllama


def get_llm(model_name: str = "qwen3:4b-instruct", temperature: float = 0.0) -> ChatOllama:

    return ChatOllama(
        model=model_name,
        temperature=temperature,
        base_url="http://127.0.0.1:11434"
    )