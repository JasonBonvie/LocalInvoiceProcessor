from typing import Tuple

from crewai.lite_agent import LiteAgentOutput

from aliaxis_rfp_generation.clients.openai_client import (
    call_openai_structured_output,
    create_openai_client,
)
from aliaxis_rfp_generation.types import EnhancedEvaluationScore, EvaluationScore

EVALUATOR_PROMPT = """You are an expert evaluator assessing product extraction and search quality for Aliaxis RFP processing.

<critical_principle>
Evaluate BOTH:
1. Did the agent extract ALL products from the chunk?
2. Did the agent make THOROUGH search efforts for EACH product?

A product with NO_MATCH is acceptable IF 3+ search variations were tried.
A product with NO_MATCH is FAILING if only 1-2 generic searches were attempted.
</critical_principle>

<inputs>
**Original Chunk:**
{chunk_text}

**Extraction Plan (includes suggested queries):**
{extraction_plan}

**Agent Output:**
{agent_output}

**Agent Messages (search history):**
{messages}
</inputs>

<evaluation_criteria>
Evaluate across these dimensions:

1. **Product Identification Completeness (30% weight)**
   - Did agent identify ALL product mentions in the chunk?
   - Count position numbers in chunk vs products in output
   - Were "wie vor" references properly resolved?

2. **Search Effort Quality (40% weight)** ← MOST IMPORTANT
   - Did agent make 3+ distinct search attempts per product?
   - Were queries from extraction plan tried?
   - Were German technical terms used (Muffe, Kugelhahn, Verschraubung)?
   - Were dimensions included (d63, DN 50, SDR 11)?
   - Were material variations tried (PP-H, PVC-U, PE-HD)?
   - Did agent DISCOVER and USE family names from search results?

3. **Match Accuracy (20% weight)**
   - For matched products: do dimensions match (d AND DN for valves)?
   - Were partial matches identified and explained?

4. **Persistence (10% weight)**
   - When no match found, did agent try alternative approaches?
   - Did agent suggest ALTERNATIVE materials when exact not available?
</evaluation_criteria>

<search_strategy_ratings>
Rate EACH product's search effort:

**THOROUGH**: 3+ searches, tried plan queries, German terms, dimensions included → PASS
**ADEQUATE**: 2-3 searches, reasonable variation → PASS
**INSUFFICIENT**: 1-2 searches, missed plan queries → FAIL, needs retry
**LAZY**: 0-1 searches, no effort → FAIL, needs retry
</search_strategy_ratings>

<critical_failure_conditions>
Automatically FAIL (passed=false) if:
- Products in chunk > products extracted (completeness_ratio < 0.8)
- ANY product has LAZY search strategy (0-1 attempts)
- >30% of products have INSUFFICIENT strategy
- Agent provided matches without any documented search evidence
</critical_failure_conditions>

<actionable_feedback>
For products rated INSUFFICIENT or LAZY, provide:
1. untried_plan_queries: Queries from plan not attempted
2. suggested_new_queries: Additional query suggestions with German terms + dimensions

Example:
- product_name: "Kugelhahn aus PP-H, DN 50"
- search_strategy_quality: "INSUFFICIENT"
- issues: ["Only 1 search", "Didn't try material variations", "Didn't use discovered family names"]
- untried_plan_queries: ["PP Kugelhahn Verschraubung d63", "Kugelhahn PP-H d63 DN50"]
- suggested_new_queries: ["PP-H Absperrkugelhahn d63", "Kugelhahn Verschraubung Einlegeteile d63"]
</actionable_feedback>

<output_format>
Return structured JSON with:
- overall_score: 0.0-1.0 (average of per-product strategy scores)
- passed: boolean based on criteria above
- products_in_plan: count of products in extraction plan
- products_processed: count of products in agent output
- completeness_ratio: products_processed / products_in_plan
- missing_products: list of position numbers not processed
- product_evaluations: array with per-product breakdown
- products_with_insufficient_search: list of product names with INSUFFICIENT or LAZY strategy
- priority_actions: ordered list of specific retry actions (max 5)
- summary_feedback: 2-3 sentence actionable summary
</output_format>"""


def evaluate_agent_output(
    chunk_text: str,
    extraction_plan: str,
    product_count: int = 1,
    threshold: float = 0.7,
):
    """
    Factory function that returns a guardrail function for agent output evaluation.

    Evaluates BOTH:
    1. Completeness: Did agent process all products from the plan?
    2. Search depth: Did agent make thorough search efforts for each product?

    Args:
        chunk_text: The original chunk text provided as input
        extraction_plan: The extraction plan that should guide the agent
        product_count: Number of products expected from the extraction plan
        threshold: Minimum score required to pass (default: 0.7)

    Returns:
        A guardrail function that takes agent_output and returns (is_valid, feedback)
    """

    def guardrail(agent_output: LiteAgentOutput) -> Tuple[bool, str]:
        """Guardrail function that evaluates agent output"""

        # Create OpenAI client
        client = create_openai_client()

        # Format the evaluation prompt
        user_prompt = EVALUATOR_PROMPT.format(
            chunk_text=chunk_text,
            extraction_plan=extraction_plan,
            agent_output=str(agent_output),
            messages=str(agent_output.messages),
        )

        # Use OpenAI structured output for guaranteed JSON response
        evaluation: EnhancedEvaluationScore = call_openai_structured_output(
            client=client,
            model="gpt-4.1",
            system_prompt="You are an expert evaluator assessing extraction completeness and search quality. Always respond with valid JSON matching the schema.",
            user_prompt=user_prompt,
            output_schema=EnhancedEvaluationScore,
            temperature=0.3,
        )

        print(f"Score: {evaluation.overall_score:.2f}")
        print(f"Passed: {evaluation.passed}")
        print(f"Completeness: {evaluation.products_processed}/{evaluation.products_in_plan}")

        # Build actionable feedback string for the agent
        if not evaluation.passed:
            feedback_parts = [
                f"RETRY NEEDED - Score: {evaluation.overall_score:.2f}",
                f"Completeness: {evaluation.products_processed}/{evaluation.products_in_plan} ({evaluation.completeness_ratio:.0%})",
                "",
            ]

            if evaluation.missing_products:
                feedback_parts.append(f"## Missing products: {', '.join(evaluation.missing_products)}")
                feedback_parts.append("")

            feedback_parts.append("## Products with insufficient search strategy:")

            for prod_eval in evaluation.product_evaluations:
                if prod_eval.search_strategy_quality in ["INSUFFICIENT", "LAZY"]:
                    feedback_parts.append(f"\n### {prod_eval.product_name}")
                    if prod_eval.position_number:
                        feedback_parts.append(f"Position: {prod_eval.position_number}")
                    feedback_parts.append(
                        f"Strategy: {prod_eval.search_strategy_quality}"
                    )
                    feedback_parts.append(
                        f"Search attempts: {prod_eval.search_attempts_observed}"
                    )

                    if prod_eval.issues:
                        feedback_parts.append(f"Issues: {', '.join(prod_eval.issues)}")

                    if prod_eval.untried_plan_queries:
                        feedback_parts.append("Untried queries from plan:")
                        for query in prod_eval.untried_plan_queries:
                            feedback_parts.append(f'  - "{query}"')

                    if prod_eval.suggested_new_queries:
                        feedback_parts.append("Additional suggested queries:")
                        for query in prod_eval.suggested_new_queries:
                            feedback_parts.append(f'  - "{query}"')

                    if prod_eval.reasoning:
                        feedback_parts.append(f"Reasoning: {prod_eval.reasoning}")

            if evaluation.priority_actions:
                feedback_parts.append("\n## Priority Actions:")
                for i, action in enumerate(evaluation.priority_actions, 1):
                    feedback_parts.append(f"{i}. {action}")

            return (False, "\n".join(feedback_parts))

        # Passed - return summary
        return (True, evaluation.summary_feedback)

    return guardrail
