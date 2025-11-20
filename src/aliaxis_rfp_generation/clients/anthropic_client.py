import os
from typing import Type, TypeVar

import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

T = TypeVar("T", bound=BaseModel)


class AnthropicClient:
    def __init__(self):
        self.client = anthropic.AsyncAnthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
        self.sync_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    async def call_anthropic(
        self, prompt: str, model: str = "claude-haiku-4-5", max_tokens: int = 1024
    ) -> str:
        """
        Calls the Anthropic API with a given prompt and model.
        """
        message = await self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    def call_sync(
        self, prompt: str, model: str = "claude-haiku-4-5", max_tokens: int = 1024
    ) -> str:
        """
        Synchronous version of call_anthropic.

        Calls the Anthropic API with a given prompt and model.
        Use this in synchronous contexts like guardrail dynamic feedback generation.

        Args:
            prompt: The prompt to send to Claude
            model: The Claude model to use (default: claude-haiku-4-5)
            max_tokens: Maximum tokens in response (default: 1024)

        Returns:
            Response text from Claude
        """
        message = self.sync_client.messages.create(
            model=model,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.content[0].text

    async def call_anthropic_structured(
        self,
        prompt: str,
        output_model: Type[T],
        model: str = "claude-sonnet-4-5",
        max_tokens: int = 4096,
    ) -> T:
        """
        Calls the Anthropic API with structured output using the beta parse endpoint.

        Args:
            prompt: The prompt to send to Claude
            output_model: Pydantic model defining the expected output structure
            model: The Claude model to use (must support structured outputs)
            max_tokens: Maximum tokens in response

        Returns:
            Parsed output as an instance of the provided Pydantic model
        """
        response = await self.client.beta.messages.parse(
            model=model,
            betas=["structured-outputs-2025-11-13"],
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
            output_format=output_model,
        )
        return response.parsed_output

    def call_anthropic_structured_sync(
        self,
        prompt: str,
        output_model: Type[T],
        model: str = "claude-sonnet-4-5",
        max_tokens: int = 4096,
    ) -> T:
        """
        Synchronous version of call_anthropic_structured.

        Calls the Anthropic API with structured output using the beta parse endpoint.
        Use this in synchronous contexts like Opik metrics.

        Args:
            prompt: The prompt to send to Claude
            output_model: Pydantic model defining the expected output structure
            model: The Claude model to use (must support structured outputs)
            max_tokens: Maximum tokens in response

        Returns:
            Parsed output as an instance of the provided Pydantic model
        """
        response = self.sync_client.beta.messages.parse(
            model=model,
            betas=["structured-outputs-2025-11-13"],
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
            output_format=output_model,
        )
        return response.parsed_output


def call_anthropic_structured_output(
    client: AnthropicClient,
    model: str,
    system_prompt: str,
    user_prompt: str,
    output_schema: Type[T],
    temperature: float = 0.1,
) -> T:
    """
    Helper function for calling Anthropic API with structured output.

    Args:
        client: AnthropicClient instance
        model: Model to use
        system_prompt: System prompt text
        user_prompt: User prompt text
        output_schema: Pydantic model for output structure
        temperature: Temperature for sampling

    Returns:
        Parsed output as instance of output_schema
    """
    response = client.sync_client.beta.messages.parse(
        model=model,
        betas=["structured-outputs-2025-11-13"],
        max_tokens=4096,
        temperature=temperature,
        system=[{"type": "text", "text": system_prompt}],
        messages=[{"role": "user", "content": user_prompt}],
        output_format=output_schema,
    )
    return response.parsed_output
