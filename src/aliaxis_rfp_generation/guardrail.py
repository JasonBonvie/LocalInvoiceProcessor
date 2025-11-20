import os
from typing import Any, Dict, Tuple

from crewai.lite_agent import LiteAgentOutput
from opik.evaluation.metrics import AnswerRelevance, ContextPrecision


# Context describing product matching requirements for evaluation
PRODUCT_MATCHING_CONTEXT = """For each product requirement extracted from the RFP, a matching Aliaxis catalogue product must be identified.

A successful extraction requires:
- Each RFP product matched with an Aliaxis catalogue product (including SKU/Best.-Nr.)
- High match quality between RFP requirements and Aliaxis product specifications
- Minimal gaps between requested specifications and catalogue product specifications
- Clear documentation of any gaps that exist between RFP requirements and matched products"""


# Expected output template based on RFPExtractionProducts Pydantic model
EXPECTED_OUTPUT_TEMPLATE = """A complete product extraction with successful matches:
- List of products, each containing:
  - RFP product details (name, description, specifications, quantity with units)
  - Matched Aliaxis catalogue product (name, description, SKU/Best.-Nr.)
  - Aliaxis product technical specifications
  - Specification comparison showing match quality
  - Documented gaps (should be minimal for good matches)
All information in original document language."""


class OpikGuardrail:
    """
    Guardrail using Opik metrics to evaluate LiteAgent task outputs.

    Uses two metrics:
    - AnswerRelevance (50%): Validates extraction addresses chunk requirements and matches products
    - ContextPrecision (50%): Ensures extraction format is correct and matches are high quality
    """

    def __init__(
        self,
        threshold: float = 0.7,
        weights: Dict[str, float] = None,
        model: str = "anthropic/claude-haiku-4-5",
    ):
        """
        Initialize the OpikGuardrail.

        Args:
            threshold: Minimum unified score required to pass (default: 0.7)
            weights: Optional custom weights for metrics. Defaults to balanced weights.
            model: LLM model for Opik metrics (default: anthropic/claude-haiku-4-5)
        """
        # Validate Anthropic API key
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable must be set for Opik metrics"
            )

        self.threshold = threshold

        # Initialize Opik metrics with Anthropic model
        self.relevance_metric = AnswerRelevance(model=model)
        self.precision_metric = ContextPrecision(model=model)

        # Set weights (default: 50%, 50%)
        self.weights = weights or {
            "relevance": 0.5,
            "precision": 0.5,
        }

        # Normalize weights to sum to 1.0
        total_weight = sum(self.weights.values())
        self.weights = {k: v / total_weight for k, v in self.weights.items()}

    def _calculate_concrete_metrics(self, agent_output: LiteAgentOutput) -> Dict[str, Any]:
        """
        Calculate simplified concrete metrics from structured Pydantic output.

        Metrics:
        - match_rate: % of products with at least 1 SKU found
        - sku_extraction_rate: % of matched products where SKU was successfully extracted
        - total_products: Total products identified in RFP chunk
        - products_with_skus: Count of products with SKUs found

        Args:
            agent_output: LiteAgentOutput containing Pydantic model with extraction results

        Returns:
            Dict with metrics or error information
        """
        try:
            # Access structured output from agent_output.pydantic
            # This should be RFPExtractionProducts instance
            extraction_result = agent_output.pydantic

            # Handle case where pydantic is None
            if extraction_result is None:
                return {
                    "match_rate": 0.0,
                    "sku_extraction_rate": 0.0,
                    "total_products": 0,
                    "products_with_skus": 0,
                    "parse_error": True,
                    "error_message": "No pydantic output available"
                }

            # Access products list
            total_products = len(extraction_result.products)

            if total_products == 0:
                return {
                    "match_rate": 0.0,
                    "sku_extraction_rate": 0.0,
                    "total_products": 0,
                    "products_with_skus": 0,
                    "parse_error": False
                }

            # Count products with SKUs
            products_with_skus = sum(
                1 for p in extraction_result.products
                if len(p.aliaxis_product_sku) > 0
            )

            # Calculate match rate
            match_rate = products_with_skus / total_products

            # Calculate SKU extraction rate
            # (of products marked as matched, how many have SKUs?)
            matched_products = sum(
                1 for p in extraction_result.products
                if p.match_score in ["EXCELLENT", "GOOD", "PARTIAL"]
            )

            if matched_products > 0:
                sku_extraction_rate = products_with_skus / matched_products
            else:
                sku_extraction_rate = 0.0

            return {
                "match_rate": round(match_rate, 3),
                "sku_extraction_rate": round(sku_extraction_rate, 3),
                "total_products": total_products,
                "products_with_skus": products_with_skus,
                "parse_error": False
            }

        except Exception as e:
            return {
                "match_rate": 0.0,
                "sku_extraction_rate": 0.0,
                "total_products": 0,
                "products_with_skus": 0,
                "parse_error": True,
                "error_message": str(e)
            }

    def evaluate(
        self,
        agent_output: LiteAgentOutput,
        chunk_text: str,
        extraction_plan: str,
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Evaluate agent output using hybrid scoring: Opik metrics + concrete metrics.

        Args:
            agent_output: LiteAgentOutput from CrewAI agent execution
            chunk_text: The original chunk text provided as input
            extraction_plan: The extraction plan that should guide the agent

        Returns:
            Tuple of (is_valid, feedback_dict)
            - is_valid: True if hybrid_score >= threshold AND concrete metrics pass
            - feedback_dict: Dict containing all scores, feedback, and retry suggestions
        """
        # Extract the raw output from LiteAgentOutput
        output_text = agent_output.raw

        # Calculate individual Opik metric scores
        individual_scores = {}

        # 1. Answer Relevance - does extraction address chunk requirements and match products
        try:
            relevance_result = self.relevance_metric.score(
                input=chunk_text,
                output=output_text,
                context=[PRODUCT_MATCHING_CONTEXT],
                messages=agent_output.messages,
            )
            individual_scores["relevance"] = {
                "score": relevance_result.value,
                "reason": relevance_result.reason,
            }
        except Exception as e:
            individual_scores["relevance"] = {
                "score": 0.0,
                "reason": f"Error calculating relevance: {str(e)}",
            }

        # 2. Context Precision - is extraction format correct with high-quality matches
        try:
            precision_result = self.precision_metric.score(
                input=chunk_text,
                output=output_text,
                expected_output=EXPECTED_OUTPUT_TEMPLATE,
                context=[PRODUCT_MATCHING_CONTEXT],
                messages=agent_output.messages,
            )
            individual_scores["precision"] = {
                "score": precision_result.value,
                "reason": precision_result.reason,
            }
        except Exception as e:
            individual_scores["precision"] = {
                "score": 0.0,
                "reason": f"Error calculating precision: {str(e)}",
            }

        # Calculate Opik unified score (weighted average)
        opik_unified_score = sum(
            individual_scores[metric]["score"] * weight
            for metric, weight in self.weights.items()
        )

        # Calculate concrete metrics from structured output
        concrete_metrics = self._calculate_concrete_metrics(agent_output)

        # Calculate concrete score based on thresholds
        # match_rate >= 0.5 contributes 1.0, else contributes match_rate * 2
        match_rate_score = (
            1.0 if concrete_metrics.get("match_rate", 0) >= 0.5
            else concrete_metrics.get("match_rate", 0) * 2
        )

        # sku_extraction_rate >= 0.8 contributes 1.0, else contributes sku_extraction_rate * 1.25
        sku_score = (
            1.0 if concrete_metrics.get("sku_extraction_rate", 0) >= 0.8
            else concrete_metrics.get("sku_extraction_rate", 0) * 1.25
        )

        # Combine with equal weights (0.5 each)
        concrete_score = 0.5 * match_rate_score + 0.5 * sku_score

        # Calculate hybrid score: 50% Opik + 50% concrete metrics
        hybrid_score = 0.5 * opik_unified_score + 0.5 * concrete_score

        # Enhanced retry triggers
        # Fail if:
        # 1. Hybrid score < threshold (default 0.7)
        # 2. OR match_rate < 0.5 (less than half products matched)
        # 3. OR sku_extraction_rate < 0.8 (when matches exist)
        is_valid = (
            hybrid_score >= self.threshold
            and concrete_metrics.get("match_rate", 0) >= 0.5
            and (
                concrete_metrics.get("sku_extraction_rate", 0) >= 0.8
                or concrete_metrics.get("products_with_skus", 0) == 0
            )
        )

        # Identify failed metrics (below 0.8 threshold per metric)
        failed_metrics = [
            {
                "metric": metric,
                "score": scores["score"],
                "reason": scores["reason"],
                "weight": self.weights[metric],
            }
            for metric, scores in individual_scores.items()
            if scores["score"] < 0.8
        ]

        # Generate base feedback message
        feedback_message = self._generate_feedback_message(
            hybrid_score, individual_scores, failed_metrics, is_valid
        )

        # Generate base retry suggestions
        retry_suggestions = self._generate_retry_suggestions(failed_metrics)

        # Generate dynamic feedback if validation failed
        dynamic_feedback = ""
        if not is_valid:
            dynamic_feedback = self._generate_dynamic_feedback(
                concrete_metrics,
                individual_scores,
                agent_output,
                chunk_text,
            )

        # Build comprehensive feedback dictionary with new structure
        feedback = {
            "passed": is_valid,
            "hybrid_score": round(hybrid_score, 3),
            "threshold": self.threshold,
            # Opik LLM scores (semantic quality)
            "opik_scores": {
                "unified": round(opik_unified_score, 3),
                "relevance": {
                    "score": round(individual_scores["relevance"]["score"], 3),
                    "weight": self.weights["relevance"],
                    "reason": individual_scores["relevance"]["reason"],
                },
                "precision": {
                    "score": round(individual_scores["precision"]["score"], 3),
                    "weight": self.weights["precision"],
                    "reason": individual_scores["precision"]["reason"],
                },
            },
            # Concrete metrics (extraction success)
            "concrete_metrics": concrete_metrics,
            "concrete_score": round(concrete_score, 3),
            # Dynamic feedback from Anthropic
            "dynamic_feedback": dynamic_feedback,
            "retry_suggestions": retry_suggestions,
            # Metadata
            "failed_metrics": failed_metrics,
            "feedback_message": feedback_message,
        }

        if is_valid:
            return (True, feedback)
        else:
            return (False, feedback)

    def _generate_feedback_message(
        self,
        unified_score: float,
        individual_scores: Dict,
        failed_metrics: list,
        is_valid: bool,
    ) -> str:
        """Generate human-readable feedback message."""
        if is_valid:
            return f"✓ Evaluation PASSED - Unified score: {unified_score:.3f} (threshold: {self.threshold})"

        message_parts = [
            f"✗ Evaluation FAILED - Unified score: {unified_score:.3f} (threshold: {self.threshold})",
            "\nMetric Breakdown:",
        ]

        for metric, scores in individual_scores.items():
            status = "✓" if scores["score"] >= 0.8 else "✗"
            message_parts.append(
                f"  {status} {metric.capitalize()}: {scores['score']:.3f} (weight: {self.weights[metric]:.2f})"
            )

        if failed_metrics:
            message_parts.append("\nFailed Metrics Details:")
            for fm in failed_metrics:
                message_parts.append(
                    f"  • {fm['metric'].capitalize()}: {fm['score']:.3f} - {fm['reason']}"
                )

        return "\n".join(message_parts)

    def _generate_retry_suggestions(self, failed_metrics: list) -> list:
        """Generate actionable retry suggestions based on failed metrics."""
        suggestions = []

        for fm in failed_metrics:
            metric_name = fm["metric"]

            if metric_name == "relevance":
                suggestions.append(
                    "⚠ Low relevance: The extraction may not fully address the requirements in the chunk. "
                    "Ensure all RFP product requirements are identified and matched with Aliaxis catalogue products. "
                    "Verify each product has a match with SKU and specifications."
                )

            elif metric_name == "precision":
                suggestions.append(
                    "⚠ Context precision issue: The extraction format or matching quality may not meet expectations. "
                    "Ensure matches are high quality with minimal gaps between RFP requirements and catalogue specifications. "
                    "Verify all specifications are compared and gaps are clearly documented."
                )

        return suggestions

    def _identify_performance_issues(
        self, concrete_metrics: Dict, opik_scores: Dict
    ) -> str:
        """
        Identify which specific metrics failed and format for feedback prompt.

        Args:
            concrete_metrics: Dict with match_rate, sku_extraction_rate, etc.
            opik_scores: Dict with relevance and precision scores

        Returns:
            Formatted string describing performance issues
        """
        issues = []

        # Check concrete metrics
        if concrete_metrics.get("parse_error"):
            issues.append(
                f"PARSE ERROR: {concrete_metrics.get('error_message', 'Unknown error')}"
            )

        if concrete_metrics.get("match_rate", 0) < 0.5:
            issues.append(
                f"LOW MATCH RATE: Only {concrete_metrics['match_rate']:.1%} of products have catalogue matches "
                f"({concrete_metrics['products_with_skus']}/{concrete_metrics['total_products']} products)"
            )

        if (
            concrete_metrics.get("sku_extraction_rate", 0) < 0.8
            and concrete_metrics.get("products_with_skus", 0) > 0
        ):
            issues.append(
                f"MISSING SKUs: Products matched but SKU extraction rate only {concrete_metrics['sku_extraction_rate']:.1%}"
            )

        if concrete_metrics.get("products_with_skus", 0) == 0:
            issues.append("NO SKUs FOUND: No product SKUs extracted from catalogue")

        # Check Opik scores
        if opik_scores.get("relevance", {}).get("score", 0) < 0.7:
            issues.append(
                f"LOW RELEVANCE: Opik relevance score {opik_scores['relevance']['score']:.2f}"
            )

        if opik_scores.get("precision", {}).get("score", 0) < 0.7:
            issues.append(
                f"LOW PRECISION: Opik precision score {opik_scores['precision']['score']:.2f}"
            )

        return "\n".join(issues) if issues else "No critical issues identified"

    def _generate_dynamic_feedback(
        self,
        concrete_metrics: Dict,
        opik_scores: Dict,
        agent_output: LiteAgentOutput,
        chunk_text: str,
    ) -> str:
        """
        Generate dynamic, context-aware feedback using Anthropic LLM.

        Analyzes which metrics failed and generates specific retry suggestions
        based on the actual extraction output and performance issues.

        Args:
            concrete_metrics: Dict with match_rate, sku_extraction_rate, etc.
            opik_scores: Dict with relevance and precision scores
            agent_output: The agent's output to analyze
            chunk_text: The original chunk text

        Returns:
            Context-aware feedback string with specific retry suggestions
        """
        try:
            from aliaxis_rfp_generation.clients.anthropic_client import AnthropicClient

            client = AnthropicClient()

            # Get performance issues summary
            performance_issues = self._identify_performance_issues(
                concrete_metrics, opik_scores
            )

            # Get first 2000 chars of output for context
            output_preview = agent_output.raw[:2000]

            feedback_prompt = f"""You are evaluating an RFP product extraction agent's performance.

<extraction_output>
{output_preview}
</extraction_output>

<quality_metrics>
Match Rate: {concrete_metrics.get('match_rate', 0):.1%} ({concrete_metrics.get('products_with_skus', 0)}/{concrete_metrics.get('total_products', 0)} products)
SKU Extraction Rate: {concrete_metrics.get('sku_extraction_rate', 0):.1%}
Opik Relevance: {opik_scores.get('relevance', {}).get('score', 0):.2f}
Opik Precision: {opik_scores.get('precision', {}).get('score', 0):.2f}
</quality_metrics>

<performance_issues>
{performance_issues}
</performance_issues>

Generate 2-3 specific, actionable retry suggestions to improve extraction quality. Focus on:
1. Dimension matching issues (if SKU extraction rate is low) - emphasize matching d/d1/d2 columns to RFP dimensions FIRST, then extracting SKU from Best.-Nr. column
2. Search strategy improvements (if match rate is low) - suggest dimension-focused queries
3. Table parsing issues (if products matched but no SKUs) - remind to parse dimension columns before Best.-Nr.

Be concise and specific. Reference the actual output when possible."""

            response = client.call_sync(feedback_prompt, max_tokens=500)
            return response

        except Exception as e:
            # Fallback to generic feedback if dynamic generation fails
            return f"Dynamic feedback generation failed: {str(e)}. Please review metrics and retry suggestions above."

    def create_guardrail_function(
        self, chunk_text: str, extraction_plan: str
    ) -> callable:
        """
        Create a guardrail function with CrewAI Agent-compatible signature.

        This method creates a closure that captures chunk_text and extraction_plan,
        returning a function that accepts only LiteAgentOutput as required by
        CrewAI's Agent guardrail parameter.

        Args:
            chunk_text: The original chunk text provided as input
            extraction_plan: The extraction plan that should guide the agent

        Returns:
            A function with signature (LiteAgentOutput) -> Tuple[bool, str]
            that can be used as a CrewAI Agent guardrail.

        Example:
            >>> guardrail = OpikGuardrail()
            >>> guardrail_fn = guardrail.create_guardrail_function(
            ...     chunk_text=chunk["chunk_text"],
            ...     extraction_plan=state.extraction_plan
            ... )
            >>> agent = Agent(
            ...     role="...",
            ...     guardrail=guardrail_fn,
            ...     llm=llm
            ... )
        """

        def guardrail_fn(agent_output: LiteAgentOutput) -> Tuple[bool, Any]:
            """Guardrail function compatible with CrewAI Agent."""
            is_valid, feedback = self.evaluate(
                agent_output, chunk_text, extraction_plan
            )

            if is_valid:
                # Validation passed - return the processed result
                return (True, agent_output.raw.strip())
            else:
                # Validation failed - return formatted error message
                error_parts = [feedback["feedback_message"]]

                if feedback.get("retry_suggestions"):
                    error_parts.append("\nRetry Suggestions:")
                    for suggestion in feedback["retry_suggestions"]:
                        error_parts.append(suggestion)

                return (False, "\n".join(error_parts))

        return guardrail_fn


def evaluate_agent_output(
    agent_output: LiteAgentOutput,
    chunk_text: str,
    extraction_plan: str,
    threshold: float = 0.9,
) -> Tuple[bool, Dict[str, Any]]:
    """
    Convenience function to evaluate agent output using Opik guardrail.

    Args:
        agent_output: LiteAgentOutput from CrewAI agent execution
        chunk_text: The original chunk text provided as input
        extraction_plan: The extraction plan that should guide the agent
        threshold: Minimum unified score required to pass (default: 0.9)

    Returns:
        Tuple of (is_valid, feedback_dict)

    Example:
        >>> result = agent.kickoff(task)
        >>> is_valid, feedback = evaluate_agent_output(
        ...     agent_output=result,
        ...     chunk_text=chunk["chunk_text"],
        ...     extraction_plan=state.extraction_plan
        ... )
        >>> if not is_valid:
        ...     print(feedback["feedback_message"])
        ...     for suggestion in feedback["retry_suggestions"]:
        ...         print(suggestion)
    """
    guardrail = OpikGuardrail(threshold=threshold)
    return guardrail.evaluate(agent_output, chunk_text, extraction_plan)
