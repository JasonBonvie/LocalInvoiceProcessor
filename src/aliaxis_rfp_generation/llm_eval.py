"""Simplified LLM evaluation for RFP extraction quality.

Focuses on two dimensions only:
1. Search effort quality - Did the agent make reasonable search attempts?
2. Match accuracy - When matches are found, are they correct?

Uses Anthropic structured outputs (claude-sonnet-4-5) with threshold-based pass/fail.
No hard failure conditions - just overall_score >= 0.7 to pass.
"""

from typing import Tuple

from crewai.lite_agent import LiteAgentOutput

from aliaxis_rfp_generation.clients.anthropic_client import AnthropicClient
from aliaxis_rfp_generation.types import SimpleEvaluationScore

EVALUATOR_PROMPT = """Bewerte die Extraktionsausgabe des Agenten auf Suchaufwand und Treffergenauigkeit.

<inputs>
**Chunk:**
{chunk_text}

**Extraktionsplan:**
{extraction_plan}

**Agentenausgabe:**
{agent_output}

**Suchverlauf (Tool-Aufrufe):**
{messages}
</inputs>

<core_principle>
Der Agent soll das strukturierte Suchprotokoll befolgen:
- Minimum 2 Suchanfragen pro Produkt dokumentieren (max 4)
- Discovery-basierte Verfeinerung nutzen (Produktfamiliennamen aus Ergebnissen in Folgesuchen verwenden)
- Bei GOOD/PARTIAL weitersuchen bis EXCELLENT oder 4 Versuche erschöpft

GOOD/PARTIAL mit vollständigem Suchprotokoll (2-4 Suchen, Discovery genutzt) = akzeptabel.
GOOD/PARTIAL mit unvollständigem Protokoll = niedrigerer Score, Retry empfohlen.
</core_principle>

<language_check>
**KRITISCH: Prüfe ob Suchanfragen auf Deutsch sind!**

Der Katalog ist auf Deutsch indexiert. Englische Suchbegriffe führen zu schlechten Ergebnissen.

Wenn der Agent englische Begriffe verwendet hat (z.B. "ball valve", "butterfly valve", "actuator", "insert piece"),
dann ist der search_effort_score AUTOMATISCH niedrig (max 0.3) und das Feedback MUSS die deutschen Alternativen nennen:
- ball valve → Kugelhahn
- butterfly valve → Absperrklappe
- actuator → Stellantrieb / Antrieb
- union → Verschraubung
- insert piece → Einlegeteil
- socket → Muffe / Klebemuffe
</language_check>

<evaluation_criteria>
1. **Suchaufwand-Qualität (50%)**
   Prüfe ob der Agent das strukturierte Suchprotokoll befolgt hat:

   **Guter Suchaufwand (Score 0.7-1.0) erfordert:**
   - Minimum 2 dokumentierte Suchanfragen pro Produkt (max 4)
   - Progressive Verfeinerung sichtbar (direkt → vereinfacht → entdeckt → Alternativen)
   - Discovery-basierte Verfeinerung: Wenn Produktfamiliennamen gefunden wurden (z.B. VKD DualBlock), wurden sie in Folgesuchen verwendet
   - Alle Suchanfragen auf Deutsch
   - AUSNAHME: Bei EXCELLENT Treffern (Konfidenz >0.9) ist auch 1-2 Suchanfragen akzeptabel

   **Unzureichender Suchaufwand (Score 0.3-0.5):**
   - Weniger als 2 Suchanfragen dokumentiert (außer bei EXCELLENT mit Konfidenz >0.9)
   - Keine Discovery-Nutzung: Produktfamiliennamen gefunden aber nicht in Folgesuchen verwendet
   - GOOD/PARTIAL Treffer ohne weitere Suchversuche

   **Automatisch niedrig (max 0.3):**
   - Englische Suchbegriffe verwendet (ball valve, actuator, etc.)

   Score 0.0-1.0

2. **Treffergenauigkeit (50%)**
   Bewerte die Korrektheit der gefundenen Produkte:

   - Sind die Dimensionen korrekt (d für Suche, DN zur Verifizierung)?
   - Sind die Konfidenzwerte (EXCELLENT/GOOD/PARTIAL) angemessen?
   - Bei NO_MATCH: Wurden mindestens 2 sinnvolle Suchvarianten dokumentiert?

   Score 0.0-1.0
</evaluation_criteria>

<scoring>
Die Gewichtung hängt von der Treffergenauigkeit ab:
- Bei match_accuracy >= 0.8: overall_score = search_effort × 0.10 + match_accuracy × 0.90
- Bei match_accuracy >= 0.5: overall_score = search_effort × 0.35 + match_accuracy × 0.65
- Sonst: overall_score = search_effort × 0.60 + match_accuracy × 0.40

passed = overall_score >= 0.7
</scoring>

<feedback_guidelines>
Wenn passed=false, gib präzises Feedback auf DEUTSCH (2-3 Sätze max):
- Nenne den Hauptmangel (z.B. "Englische Suchbegriffe verwendet statt deutscher Fachbegriffe")
- Gib 1-2 konkrete deutsche Suchvorschläge zur Verbesserung
- Bei englischen Begriffen: Nenne die korrekten deutschen Alternativen

Beispiel-Feedback:
"Englische Suchbegriffe 'ball valve' und 'actuator' verwendet. Nutze stattdessen: 'Kugelhahn PP-H Verschraubung d63' und 'Stellantrieb Absperrklappe DN150'."

Feedback muss umsetzbar und direkt für den erneuten Versuch verwendbar sein.
</feedback_guidelines>"""


def evaluate_agent_output(
    chunk_text: str,
    extraction_plan: str,
    product_count: int = 1,
    threshold: float = 0.7,
):
    """
    Factory function that returns a guardrail function for agent output evaluation.

    Evaluates:
    1. Search effort: Did agent make reasonable search attempts?
    2. Match accuracy: Are matched products correct?

    No hard failure conditions - uses threshold-based pass/fail only.

    Args:
        chunk_text: The original chunk text provided as input
        extraction_plan: The extraction plan that should guide the agent
        product_count: Number of products expected (not used in simplified eval)
        threshold: Minimum score required to pass (default: 0.7)

    Returns:
        A guardrail function that takes agent_output and returns (is_valid, feedback)
    """

    def guardrail(agent_output: LiteAgentOutput) -> Tuple[bool, str]:
        """Guardrail function that evaluates agent output using Anthropic."""

        # Create Anthropic client
        client = AnthropicClient()

        # Format the evaluation prompt
        user_prompt = EVALUATOR_PROMPT.format(
            chunk_text=chunk_text,
            extraction_plan=extraction_plan,
            agent_output=str(agent_output),
            messages=str(agent_output.messages),
        )

        # Use Anthropic structured output for guaranteed schema response
        evaluation: SimpleEvaluationScore = client.call_anthropic_structured_sync(
            prompt=user_prompt,
            output_model=SimpleEvaluationScore,
            model="claude-sonnet-4-5",
            max_tokens=1024,
        )

        print(f"Score: {evaluation.overall_score:.2f}")
        print(f"  Search effort: {evaluation.search_effort_score:.2f}")
        print(f"  Match accuracy: {evaluation.match_accuracy_score:.2f}")
        print(f"Passed: {evaluation.passed}")

        # Simple pass/fail based on threshold - no complex feedback generation
        return (evaluation.passed, evaluation.feedback)

    return guardrail
