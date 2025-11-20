from typing import Optional

from crewai.tools import BaseTool
from pydantic import PrivateAttr

from aliaxis_rfp_generation.clients.anthropic_client import (
    AnthropicClient,
    call_anthropic_structured_output,
)
from aliaxis_rfp_generation.utils.types import SemanticAnalysis


class SemanticAnalysisTool(BaseTool):
    """Tool for semantic analysis of RFP text to extract product requests and specifications."""

    name: str = "semantic_analyzer"
    description: str = (
        "Analyzes text semantically to identify product requests and specifications"
    )
    # Use PrivateAttr for Pydantic V2 private attributes
    _client: Optional[AnthropicClient] = PrivateAttr(default=None)

    @property
    def client(self) -> AnthropicClient:
        """Lazy initialization of Anthropic client."""
        if self._client is None:
            self._client = AnthropicClient()
        return self._client

    def _run(self, chunk_content: str) -> str:
        """Execute semantic analysis on the provided text chunk."""
        try:
            prompt = f"""
            Analyze this RFP text and extract all product requests/specifications:

            Text: {chunk_content}

            For each product request found:
            1. Product name/type (in original language)
            2. Technical specifications (in original language)
            3. Requirements/standards mentioned (in original language)
            4. Context/usage description (in original language)

            Format as structured output.
            """
            return call_anthropic_structured_output(
                client=self.client,
                model="claude-haiku-4-5",
                system_prompt=prompt,
                user_prompt=chunk_content,
                output_schema=SemanticAnalysis,
            )
        except Exception as e:
            return f"Semantic analysis error: {str(e)}"
