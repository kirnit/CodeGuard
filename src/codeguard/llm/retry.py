import time
from collections.abc import Callable
from typing import TypeVar

import httpx
from ollama import ResponseError

T = TypeVar("T")

RETRYABLE_STATUS_CODES = {
    429, 500, 502, 503, 504
}


def is_retryable(error: Exception) -> bool:

    if isinstance(error, httpx.TransportError):
        return True

    if isinstance(error, ConnectionError):
        return True

    if isinstance(error, httpx.HTTPStatusError):
        return (
            error.response.status_code
            in RETRYABLE_STATUS_CODES
        )

    if isinstance(error, ResponseError):
        return (
            error.status_code
            in RETRYABLE_STATUS_CODES
        )

    return False


def invoke_with_retry(
    operation: Callable[[], T],
    max_attempts: int = 3,
    initial_delay: float = 1.0
) -> T:

    if max_attempts < 1:
        raise ValueError("max_attempts must be positive")

    if initial_delay < 0:
        raise ValueError("initial_delay must be non-negative")

    for attempt in range(max_attempts):

        try:
            return operation()

        except Exception as error:

            if (
                not is_retryable(error)
                or attempt == max_attempts - 1
            ):
                raise

            delay = initial_delay * 2 ** attempt

            print(
                f"LLM request failed: {error}. "
                f"Retry in {delay}s "
                f"({attempt + 2}/{max_attempts})",
                flush=True
            )

            time.sleep(delay)