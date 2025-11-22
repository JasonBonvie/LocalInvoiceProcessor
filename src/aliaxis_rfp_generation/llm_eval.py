from typing import Tuple

from crewai.lite_agent import LiteAgentOutput

from aliaxis_rfp_generation.clients.openai_client import (
    call_openai_structured_output,
    create_openai_client,
)
from aliaxis_rfp_generation.types import EvaluationScore

EVALUATOR_PROMPT = """You are an expert evaluator specializing in product extraction and matching quality assessment.

Your task is to evaluate how well an agent performed product extraction and matching from a text chunk against the Aliaxis product catalogue.

<context>
You're evaluating an extraction system that:
1. Identifies product mentions in text chunks
2. Searches for matching SKUs in the Aliaxis product catalogue
3. Maps requested products to internal catalogue items
This evaluation is critical for ensuring accurate product matching in RFP (Request for Proposal) processing.
</context>

<inputs>
**Original Chunk Text:**
{chunk_text}

**Extraction Plan (agent's instructions):**
{extraction_plan}

**Agent's Output:**
{agent_output}

**Agent's Processing Messages:**
{messages}
</inputs>

<evaluation_criteria>
Evaluate the agent's performance across these key dimensions:

1. **Product Identification Completeness (30% weight)**
   - Did the agent identify ALL product mentions in the chunk?
   - Were product specifications, quantities, and requirements captured?
   - Were both explicit products (with names/specs) and implicit references identified?

2. **Search Effort Quality (40% weight)**
   - Did the agent demonstrate sufficient search attempts for each identified product?
   - Were search queries well-formulated (using appropriate keywords, variations, specifications)?
   - Did the agent try multiple search strategies when initial attempts failed?
   - Were semantic variations and technical synonyms explored?

3. **Match Accuracy (20% weight)**
   - For products that were matched, are the matches appropriate and accurate?
   - Do the matched SKUs align with the specifications mentioned in the chunk?
   - Were partial matches properly identified and explained?

4. **Persistence and Thoroughness (10% weight)**
   - When no immediate match was found, did the agent try alternative approaches?
   - Did the agent explore related products or categories?
   - Was there evidence of iterative refinement in search strategies?
</evaluation_criteria>

<scoring_guidelines>
Score the agent's performance on a 0-1 scale:

- **0.9-1.0**: Exceptional - All products identified, exhaustive search efforts, accurate matches or clear explanations why matches couldn't be found
- **0.8-0.89**: Good - Most products identified, strong search efforts, mostly accurate matches
- **0.7-0.79**: Acceptable - Key products identified, reasonable search efforts, some accurate matches
- **0.6-0.69**: Below Expected - Some products missed, limited search efforts, questionable matches
- **0.0-0.59**: Poor - Many products missed, insufficient search attempts, inaccurate or missing matches

**Critical failure conditions (automatically score < 0.6):**
- Agent completely missed obvious product mentions in the chunk
- No search attempts were made when products were clearly present
- Agent provided matches without any verification or search evidence
</scoring_guidelines>

<analysis_steps>
Perform your evaluation systematically:

1. **Inventory Check**: List all products mentioned in the chunk (explicit and implicit)
2. **Coverage Assessment**: Check which products the agent identified
3. **Search Evaluation**: For each identified product, assess the search strategy quality
4. **Match Verification**: Validate the appropriateness of any matches found
5. **Effort Assessment**: Evaluate if the agent's search persistence was appropriate
</analysis_steps>

<output_requirements>
Provide your evaluation in the following format:

**Score**: A decimal between 0.0 and 1.0 based on the criteria above

**Reason**: A concise explanation (2-3 sentences) summarizing the key factors that influenced your score. Focus on:
- What the agent did well
- What was missed or could be improved
- Whether the search effort was sufficient

**Feedback**: Specific, actionable guidance for improvement (2-4 sentences). Include:
- Concrete steps the agent should take differently next time
- Specific search strategies or keywords that should be tried
- Examples of what "good" would look like for this chunk

Remember: The goal is to ensure that when products are present in a chunk, the agent makes a genuine, thorough effort to find matching SKUs from the Aliaxis catalogue. Even if matches aren't found, the search effort should be comprehensive and well-documented.
</output_requirements>"""


def evaluate_agent_output(
    chunk_text: str,
    extraction_plan: str,
    threshold: float = 0.7,
):
    """
    Factory function that returns a guardrail function for agent output evaluation.

    Args:
        chunk_text: The original chunk text provided as input
        extraction_plan: The extraction plan that should guide the agent
        threshold: Minimum score required to pass (default: 0.7)

    Returns:
        A guardrail function that takes agent_output and returns (is_valid, feedback)
    """

    def guardrail(agent_output: LiteAgentOutput) -> Tuple[bool, str]:
        """Guardrail function that evaluates agent output"""
        print("Messages: ", agent_output.messages)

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
        evaluation: EvaluationScore = call_openai_structured_output(
            client=client,
            model="gpt-4.1-mini",
            system_prompt="You are an expert evaluator. Always respond with valid JSON matching the schema.",
            user_prompt=user_prompt,
            output_schema=EvaluationScore,
            temperature=0.3,
        )

        print("EVALUATION RESULT: ", evaluation)
        print(f"Score: {evaluation.score}")
        print(f"Reason: {evaluation.reason}")
        print(f"Feedback: {evaluation.feedback}")

        # Return (True, feedback) if passed, (False, feedback) if failed
        if evaluation.score < threshold:
            return (False, evaluation.feedback)
        else:
            return (True, evaluation.feedback)

    return guardrail
