from typing import Any, Dict, Tuple

from crewai.lite_agent import LiteAgentOutput
from opik.evaluation.metrics import AnswerRelevance, ContextPrecision


class OpikGuardrail:
    """
    Guardrail using Opik metrics to evaluate LiteAgent task outputs.

    Uses two metrics with equal weights (50% each):
    - AnswerRelevance: Validates extraction addresses chunk requirements
    - ContextPrecision: Ensures extraction plan was followed
    """

    def __init__(
        self,
        threshold: float = 0.9,
        weights: Dict[str, float] = None,
    ):
        """
        Initialize the OpikGuardrail.

        Args:
            threshold: Minimum unified score required to pass (default: 0.9)
            weights: Optional custom weights for metrics. Defaults to equal weights.
        """
        self.threshold = threshold

        # Initialize Opik metrics
        self.relevance_metric = AnswerRelevance(require_context=False)
        self.precision_metric = ContextPrecision()

        # Set weights (default to equal weights: 50% each)
        self.weights = weights or {
            "relevance": 0.5,
            "precision": 0.5,
        }

        # Normalize weights to sum to 1.0
        total_weight = sum(self.weights.values())
        self.weights = {k: v / total_weight for k, v in self.weights.items()}

    def evaluate(
        self,
        agent_output: LiteAgentOutput,
        chunk_text: str,
        extraction_plan: str,
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Evaluate agent output using Opik metrics.

        Args:
            agent_output: LiteAgentOutput from CrewAI agent execution
            chunk_text: The original chunk text provided as input
            extraction_plan: The extraction plan that should guide the agent

        Returns:
            Tuple of (is_valid, feedback_dict)
            - is_valid: True if unified_score >= threshold
            - feedback_dict: Dict containing scores, feedback, and retry suggestions
        """
        # Extract the raw output from LiteAgentOutput
        output_text = agent_output.raw

        # Calculate individual metric scores
        individual_scores = {}

        # 1. Answer Relevance - does extraction address chunk requirements
        try:
            relevance_result = self.relevance_metric.score(
                input=chunk_text,
                output=output_text,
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

        # 2. Context Precision - was extraction plan context helpful
        try:
            precision_result = self.precision_metric.score(
                input=chunk_text,
                output=output_text,  # The agent's extraction
                context=[extraction_plan],  # Plan is the context to validate
                expected_output=output_text,  # Expected format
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

        # Calculate unified score (weighted average)
        unified_score = sum(
            individual_scores[metric]["score"] * weight
            for metric, weight in self.weights.items()
        )

        # Determine pass/fail
        is_valid = unified_score >= self.threshold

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

        # Generate feedback message
        feedback_message = self._generate_feedback_message(
            unified_score, individual_scores, failed_metrics, is_valid
        )

        # Generate retry suggestions
        retry_suggestions = self._generate_retry_suggestions(failed_metrics)

        # Build comprehensive feedback dictionary
        feedback = {
            "passed": is_valid,
            "unified_score": round(unified_score, 3),
            "threshold": self.threshold,
            "individual_scores": {
                metric: {
                    "score": round(scores["score"], 3),
                    "weight": self.weights[metric],
                    "reason": scores["reason"],
                }
                for metric, scores in individual_scores.items()
            },
            "failed_metrics": failed_metrics,
            "feedback_message": feedback_message,
            "retry_suggestions": retry_suggestions,
        }

        return is_valid, feedback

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
                    "Review the chunk carefully and ensure all key product requirements are identified and extracted. "
                    "Focus on matching the specific needs mentioned."
                )

            elif metric_name == "precision":
                suggestions.append(
                    "⚠ Context precision issue: The extraction plan context may not have been properly utilized. "
                    "Re-read the extraction plan and ensure you're following its guidance for identifying products, "
                    "structuring searches, and validating results."
                )

        # Only add suggestions if there are failed metrics
        # (empty list if everything passed)

        return suggestions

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

            # Return feedback_message as the error/info message
            return is_valid, feedback["feedback_message"]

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
