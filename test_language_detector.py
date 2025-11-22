#!/usr/bin/env python3
"""Test script to check LanguageDetector behavior"""

from src.aliaxis_rfp_generation.utils.detect_language import LanguageDetector

# Test with German text
german_text = """
Dies ist ein deutscher Text. Die Muffe ist ein wichtiges Bauteil
in der Rohrleitungstechnik. Schweißfittings werden häufig verwendet.
"""

detector = LanguageDetector()
print("Testing language detection with German text:")
print("-" * 60)
result = detector.detect_language(german_text)
print("-" * 60)
print(f"Final result type: {type(result)}")
print(f"Final result value: {result}")
