"""
OpenAI client utilities and wrapper functions.
"""

from openai import OpenAI
from pydantic import BaseModel


def create_openai_client() -> OpenAI:
    """
    Create and return an OpenAI client instance.

    Returns:
        OpenAI: Configured OpenAI client
    """
    return OpenAI()


def call_openai_structured_output(
    client: OpenAI,
    model: str,
    system_prompt: str,
    user_prompt: str,
    output_schema: type[BaseModel],
    temperature: float = 0.3,
) -> BaseModel:
    """
    Parse content using OpenAI with structured output.

    Args:
        client: OpenAI client instance
        model: Model name to use (e.g., 'gpt-4o-mini')
        system_prompt: System prompt for the model
        user_prompt: User prompt with content to process
        output_schema: Pydantic model class for structured output
        temperature: Temperature for generation (default: 0.3)

    Returns:
        BaseModel: Parsed output matching the schema
    """
    completion = client.beta.chat.completions.parse(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format=output_schema,
    )

    # The parsed response is in the first choice's message
    return completion.choices[0].message.parsed
