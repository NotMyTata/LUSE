import ollama
from server.lib.logger import get_logger
from fastapi import Request

client = ollama.AsyncClient()

async def check_ollama() -> bool:
    """Check whether the Ollama server is reachable."""
    try:
        await client.list()
        return True
    except Exception:
        return False


async def get_ollama_models() -> list[dict]:
    """Return locally installed Ollama models."""
    try:
        response = await client.list()

        return [
            {
                "name": model.model,
                "size": model.size,
                "modified_at": model.modified_at.isoformat()
            }
            for model in response.models
        ]

    except Exception:
        return []


async def validate_model(model: str) -> bool:
    """Check whether a specific model is installed."""
    if not model or not model.strip():
        return False

    try:
        await client.show(model)
        return True
    except ollama.ResponseError:
        return False
    except Exception as e:
        raise RuntimeError(f"Could not validate model: {e}") from e


async def generate(request: Request, model: str, prompt: str, think: bool = False):
    """Generate LLM response from ollama."""
    import time
    logger = get_logger(id="ollama")
    logger.info(f"[ollama] START model=\"{model}\" prompt_len={len(prompt)}")
    start = time.time()

    stream = await client.generate(
        model=model,
        prompt=prompt,
        format="json",
        options={
            'temperature': 0,
            'num_ctx': 16384, 
        },
        think=think,
        stream=True
    )

    full_response = ""

    async for chunk in stream:
        if await request.is_disconnected():
            logger.info(f"[ollama] CANCELLED (client disconnected)")
            break
        full_response += chunk.response
        # print(chunk.response, end="", flush=True)
        if chunk.done:
            break

    elapsed = time.time() - start
    logger.info(f"[ollama] DONE model=\"{model}\" response_len={len(full_response)} time={elapsed:.1f}s")
    return {
        "model": model,
        "response": full_response,
        "done": True
    }