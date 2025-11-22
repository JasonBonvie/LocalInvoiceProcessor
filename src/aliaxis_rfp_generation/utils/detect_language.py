import os
import random
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel
from pypdf import PdfReader

from aliaxis_rfp_generation.clients.openai_client import (
    call_openai_structured_output,
    create_openai_client,
)

load_dotenv()

# ISO 639-2 language codes supported by Tesseract OCR
SupportedLanguages = Literal[
    "eng",  # English
    "fra",  # French
    "spa",  # Spanish
    "deu",  # German
    "ita",  # Italian
    "por",  # Portuguese
    "nld",  # Dutch
    "rus",  # Russian
    "pol",  # Polish
    "tur",  # Turkish
    "ara",  # Arabic
    "jpn",  # Japanese
    "kor",  # Korean
    "chi",  # Chinese (Simplified)
    "zho",  # Chinese (Traditional)
    "hin",  # Hindi
    "ben",  # Bengali
    "vie",  # Vietnamese
    "tha",  # Thai
    "ind",  # Indonesian
    "msa",  # Malay
    "ces",  # Czech
    "dan",  # Danish
    "fin",  # Finnish
    "gre",  # Greek
    "heb",  # Hebrew
    "hun",  # Hungarian
    "nor",  # Norwegian
    "swe",  # Swedish
    "ukr",  # Ukrainian
    "ron",  # Romanian
    "bul",  # Bulgarian
    "hrv",  # Croatian
    "srp",  # Serbian
    "slk",  # Slovak
    "slv",  # Slovenian
    "est",  # Estonian
    "lav",  # Latvian
    "lit",  # Lithuanian
    "fas",  # Persian/Farsi
    "urd",  # Urdu
    "tam",  # Tamil
    "tel",  # Telugu
    "mar",  # Marathi
    "guj",  # Gujarati
    "kan",  # Kannada
    "mal",  # Malayalam
    "ori",  # Oriya
    "pan",  # Punjabi
    "sin",  # Sinhala
]


class DetectedLanguage(BaseModel):
    """Structured output for language detection."""

    language: SupportedLanguages


class LanguageDetector:
    def __init__(self):
        """Initialize language detector with OpenAI client"""
        self.client = create_openai_client()

    def get_sample_pages_text(self, pdf_path: str, num_samples: int = 3) -> str:
        """
        Extracts text from multiple sample pages of a PDF file.

        Args:
            pdf_path: The path to the PDF file.
            num_samples: Number of pages to sample (default: 3).

        Returns:
            Combined text from sampled pages, or empty string if no text.
        """
        try:
            reader = PdfReader(pdf_path)
            num_pages = len(reader.pages)
            if num_pages == 0:
                return ""

            # Sample pages: beginning, middle, and end for better representation
            sample_indices = []
            if num_pages <= num_samples:
                sample_indices = list(range(num_pages))
            else:
                # Get pages from beginning, middle, and end
                sample_indices = [
                    0,  # First page
                    num_pages // 2,  # Middle page
                    num_pages - 1,  # Last page
                ]
                # Add more random pages if needed
                while (
                    len(sample_indices) < num_samples
                    and len(sample_indices) < num_pages
                ):
                    idx = random.randint(1, num_pages - 2)
                    if idx not in sample_indices:
                        sample_indices.append(idx)

            # Extract text from sampled pages
            text_samples = []
            for idx in sorted(sample_indices):
                page = reader.pages[idx]
                text = page.extract_text()
                if text and text.strip():
                    text_samples.append(f"Page {idx + 1}:\n{text.strip()}")

            return "\n\n".join(text_samples)
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""

    def detect_language_from_pdf(self, pdf_path: str) -> str:
        """
        Detects the language of a PDF file by sampling multiple pages.

        Args:
            pdf_path: The path to the PDF file.

        Returns:
            The detected three-letter ISO 639-2 language code (e.g., "eng").
        """
        text_sample = self.get_sample_pages_text(pdf_path)
        return self.detect_language(text_sample)

    def detect_language(self, text_sample: str) -> str:
        """
        Detects the language of a text sample using OpenAI with structured output.

        Args:
            text_sample: A sample of text to detect the language from.

        Returns:
            The detected three-letter ISO 639-2 language code (e.g., "eng").
        """
        if not text_sample.strip():
            return "eng"  # Default to English if sample is empty

        # Use more text for better detection (up to 2000 chars)
        sample_for_detection = text_sample[:2000]

        user_prompt = f"""Detect the language of this text:

{sample_for_detection}"""

        system_prompt = """You are a language detection expert. Analyze the provided text and identify its language.

Consider these factors:
1. Vocabulary and common words
2. Character sets and scripts
3. Grammar patterns
4. If the text appears to be mixed languages, identify the primary/dominant language
5. If you cannot determine with certainty, default to 'eng' (English)

Return your answer as JSON with the ISO 639-2 three-letter language code."""

        # Use OpenAI structured output
        result: DetectedLanguage = call_openai_structured_output(
            client=self.client,
            model="gpt-4.1-mini",
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            output_schema=DetectedLanguage,
            temperature=0.1,
        )

        print("Detected language: ", result.language)
        return result.language
