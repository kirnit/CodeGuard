import httpx
import pytest

from codeguard.llm.retry import invoke_with_retry


def test_retry_success():

    attempts = 0

    def operation():

        nonlocal attempts

        attempts += 1

        if attempts < 3:
            raise httpx.ReadError("Connection failed")

        return "success"

    result = invoke_with_retry(
        operation,
        initial_delay=0
    )

    assert result == "success"
    assert attempts == 3


def test_retry_limit():

    attempts = 0

    def operation():

        nonlocal attempts

        attempts += 1

        raise httpx.ReadError("Connection failed")

    with pytest.raises(httpx.ReadError):

        invoke_with_retry(
            operation,
            max_attempts=3,
            initial_delay=0
        )

    assert attempts == 3


def test_non_retryable_error():

    attempts = 0

    def operation():

        nonlocal attempts

        attempts += 1

        raise ValueError("Invalid input")

    with pytest.raises(ValueError):

        invoke_with_retry(
            operation,
            initial_delay=0
        )

    assert attempts == 1