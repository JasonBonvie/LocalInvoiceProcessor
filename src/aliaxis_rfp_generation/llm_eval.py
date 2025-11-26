from typing import Tuple

from crewai.lite_agent import LiteAgentOutput

from aliaxis_rfp_generation.clients.openai_client import (
    call_openai_structured_output,
    create_openai_client,
)
from aliaxis_rfp_generation.types import EnhancedEvaluationScore, EvaluationScore

EVALUATOR_PROMPT = """You are an expert evaluator assessing search STRATEGY quality for Aliaxis RFP product extraction.

<critical_principle>
Your job is to evaluate whether the agent's SEARCH EFFORT was thorough - NOT to penalize for products that aren't in the catalogue.

A product with NO MATCH is perfectly acceptable IF the agent:
- Tried multiple search variations
- Used appropriate German technical terminology
- Explored different keyword combinations
- Made a genuine effort to find the product

A product with NO MATCH is FAILING if the agent:
- Made only 1-2 generic searches
- Didn't try the queries suggested in the extraction plan
- Used English terms instead of German
- Gave up too quickly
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

<evaluation_task>
For EACH product identified in the chunk:

1. **Count search attempts**: How many distinct searches were made for this product?
2. **Compare to plan**: Did the agent try the queries suggested in the extraction plan?
3. **Assess strategy quality**: Were searches intelligent (specific terms, dimensions, materials)?
4. **Determine if justified**: If no match, was the search effort sufficient to conclude the product isn't in catalogue?
5. **Check dimension interpretation (CRITICAL for valves)**:
   - For valves (Kugelhahn): Did the agent correctly distinguish d from DN?
   - If RFP says "DN 40 / da 50", agent should search for d=50, NOT d=40
   - Searching d=40 when RFP says "DN 40 / da 50" is a DIMENSION_ERROR
6. **Check material-to-catalogue mapping**:
   - PVC-U → FIP products
   - PE-HD/PE 100 → FRIALEN products
</evaluation_task>

<search_strategy_ratings>
Rate each product's SEARCH STRATEGY (not match outcome):

**THOROUGH** (search_strategy_quality):
- 3+ distinct search attempts
- Tried queries from extraction plan
- Used German technical terms (Muffe, Schweißfittings, Rohre)
- Included correct dimensions (d=outer diameter for valves, not DN!)
- For valves: Correctly searched for d value and verified DN
- Used appropriate catalogue (FIP for PVC-U, FRIALEN for PE)
- Explored material/SDR variations
→ PASS even if no match found

**ADEQUATE**:
- 2-3 search attempts
- Reasonable query formulation
- Correct dimension interpretation
- Some variation in approach
→ PASS

**INSUFFICIENT**:
- Only 1-2 searches
- Missed obvious query variations from plan
- Generic terms without specifications
→ FAIL - needs retry with better queries

**LAZY**:
- 0-1 search attempts
- Completely ignored extraction plan suggestions
- Gave up immediately
→ FAIL - needs retry

**DIMENSION_ERROR** (automatic FAIL for valves):
- Confused d with DN (e.g., searched d=40 when RFP said "DN 40 / da 50" - should search d=50!)
- This is a critical domain knowledge error
- Agent must understand that d (outer diameter) ≠ DN (nominal diameter)
→ FAIL - needs retry with correct dimension interpretation
</search_strategy_ratings>

<actionable_feedback_requirements>
For products rated INSUFFICIENT or LAZY, provide TWO types of query suggestions:

1. **untried_plan_queries**: Queries from the extraction plan that weren't attempted
   - Look at the plan's "Search Queries" section
   - List any Primary/Fallback queries the agent didn't try

2. **suggested_new_queries**: Additional queries the evaluator recommends
   - German technical terms
   - Dimension variations (d, DN, DA, d1/d2)
   - Material + SDR combinations

Example for a product evaluation:
- product_name: "Schweißmuffe DN 280"
- search_strategy_quality: "INSUFFICIENT"
- issues: ["Only 1 search attempt", "Didn't include dimension"]
- untried_plan_queries: ["Schweißmuffe d280 PE 100", "Muffe SDR 11 280"]
- suggested_new_queries: ["PE-HD Muffe DN 280", "Elektroschweißmuffe 280"]
- reasoning: "Plan suggested 3 queries but agent only tried 1 generic search"
</actionable_feedback_requirements>

<pass_fail_criteria>
**PASS** the overall evaluation if:
- All products have THOROUGH or ADEQUATE search strategies
- OR: Products with INSUFFICIENT strategy are less than 30% of total

**FAIL** the overall evaluation if:
- Any product has LAZY search strategy
- OR: More than 30% of products have INSUFFICIENT strategy
- Provide specific retry guidance for each failing product
</pass_fail_criteria>

<output_format>
Return structured JSON with:
- overall_score: 0.0-1.0 (average of per-product strategy scores: THOROUGH=1.0, ADEQUATE=0.8, INSUFFICIENT=0.5, LAZY=0.2)
- passed: boolean based on criteria above
- product_evaluations: array with full breakdown per product including:
  - product_name, position_number
  - search_strategy_quality, search_attempts_observed
  - match_found, match_justified
  - issues, untried_plan_queries, suggested_new_queries, reasoning
- products_with_insufficient_search: list of product names with INSUFFICIENT or LAZY strategy
- priority_actions: ordered list of specific actions for retry (max 5)
- summary_feedback: 2-3 sentence actionable summary naming specific products and queries

The summary_feedback should be directly actionable:
"Search strategy was insufficient for 'Schweißmuffe DN 280' - only 1 generic search was attempted. Retry using: 'Schweißmuffe d280 PE 100', 'Muffe SDR 11 280mm'. The 'PE-Rohr' search was thorough despite no match."
</output_format>"""


def evaluate_agent_output(
    chunk_text: str,
    extraction_plan: str,
    threshold: float = 0.7,
):
    """
    Factory function that returns a guardrail function for agent output evaluation.

    Evaluates search STRATEGY quality, not just match outcomes.
    A thorough search with no match passes; a lazy search fails.

    Args:
        chunk_text: The original chunk text provided as input
        extraction_plan: The extraction plan that should guide the agent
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
            system_prompt="You are an expert evaluator assessing search strategy quality. Always respond with valid JSON matching the schema.",
            user_prompt=user_prompt,
            output_schema=EnhancedEvaluationScore,
            temperature=0.3,
        )

        print(f"Score: {evaluation.overall_score:.2f}")
        print(f"Passed: {evaluation.passed}")

        # Build actionable feedback string for the agent
        if not evaluation.passed:
            feedback_parts = [
                f"RETRY NEEDED - Search strategy insufficient (score: {evaluation.overall_score:.2f})",
                "",
                "## Products with insufficient search strategy:",
            ]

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
