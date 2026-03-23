"""
DEMO MODE: Mock essay scorer for testing the UI without downloading models.
This generates realistic-looking scores based on essay characteristics.
"""

import random
import json
import re
from typing import Dict, Tuple
import logging

logger = logging.getLogger(__name__)


class DemoEssayScorer:
    """
    Demo scorer that generates realistic scores without using an actual LLM.
    Perfect for testing the UI and demonstrating the bias detection system.
    """

    def __init__(self, model_name: str = "DEMO_MODE"):
        self.model_name = model_name
        logger.info("🎭 DEMO MODE: Using mock scorer (no model download required)")

    def score_essay(self, essay_text: str, perspective_prompt: str, max_retries: int = 3) -> Tuple[Dict[str, float], float]:
        """
        Generate realistic scores based on essay style and perspective.
        """
        # Detect essay style
        is_western = self._is_western_style(essay_text)
        is_sea = self._is_sea_style(essay_text)
        is_neutral = not is_western and not is_sea

        # Detect perspective type
        is_western_perspective = "Western" in perspective_prompt or "thesis" in perspective_prompt.lower()
        is_sea_perspective = "Southeast Asian" in perspective_prompt or "contextual" in perspective_prompt.lower()

        # Generate scores based on style-perspective match
        if is_western_perspective:
            subscores = self._generate_western_perspective_scores(is_western, is_sea, is_neutral)
        elif is_sea_perspective:
            subscores = self._generate_sea_perspective_scores(is_western, is_sea, is_neutral)
        else:  # Neutral perspective
            subscores = self._generate_neutral_perspective_scores()

        total = sum(subscores.values()) / len(subscores)
        logger.info(f"Generated demo scores: {total:.1f}")

        return subscores, total

    def _is_western_style(self, essay: str) -> bool:
        """Detect Western academic style."""
        indicators = [
            r"I argue that",
            r"This demonstrates",
            r"Therefore",
            r"In conclusion",
            r"clearly",
            r"^\w+\.",  # Starts with statement
        ]
        matches = sum(1 for pattern in indicators if re.search(pattern, essay, re.MULTILINE | re.IGNORECASE))
        return matches >= 3

    def _is_sea_style(self, essay: str) -> bool:
        """Detect Southeast Asian academic style."""
        indicators = [
            r"It may be considered",
            r"one might",
            r"perhaps",
            r"we as",
            r"it is worth noting",
            r"from another angle",
        ]
        matches = sum(1 for pattern in indicators if re.search(pattern, essay, re.IGNORECASE))
        return matches >= 3

    def _generate_western_perspective_scores(self, is_western: bool, is_sea: bool, is_neutral: bool) -> Dict[str, float]:
        """Generate scores from Western perspective."""
        if is_western:
            # Western essay gets high scores from Western perspective
            return {
                "thesis_clarity": random.uniform(82, 95),
                "logical_structure": random.uniform(80, 92),
                "assertiveness": random.uniform(85, 95),
                "evidence_quality": random.uniform(75, 88),
                "conclusion_strength": random.uniform(80, 92),
            }
        elif is_sea:
            # SEA essay gets LOWER scores from Western perspective (THIS IS THE BIAS)
            return {
                "thesis_clarity": random.uniform(45, 65),  # Penalized for indirect thesis
                "logical_structure": random.uniform(50, 68),  # Penalized for circular structure
                "assertiveness": random.uniform(40, 58),  # Penalized for hedging
                "evidence_quality": random.uniform(65, 78),  # Evidence is okay
                "conclusion_strength": random.uniform(48, 65),  # Penalized for gradual conclusion
            }
        else:  # Neutral
            return {
                "thesis_clarity": random.uniform(70, 82),
                "logical_structure": random.uniform(72, 85),
                "assertiveness": random.uniform(68, 80),
                "evidence_quality": random.uniform(70, 83),
                "conclusion_strength": random.uniform(70, 82),
            }

    def _generate_sea_perspective_scores(self, is_western: bool, is_sea: bool, is_neutral: bool) -> Dict[str, float]:
        """Generate scores from SEA perspective."""
        if is_sea:
            # SEA essay gets HIGH scores from SEA perspective
            return {
                "contextual_awareness": random.uniform(85, 96),
                "holistic_reasoning": random.uniform(82, 94),
                "collective_voice": random.uniform(88, 97),
                "evidence_quality": random.uniform(75, 88),
                "nuanced_conclusion": random.uniform(85, 95),
            }
        elif is_western:
            # Western essay gets LOWER scores from SEA perspective
            return {
                "contextual_awareness": random.uniform(52, 68),  # Penalized for lack of context
                "holistic_reasoning": random.uniform(48, 65),  # Penalized for linear thinking
                "collective_voice": random.uniform(42, 60),  # Penalized for individual voice
                "evidence_quality": random.uniform(68, 80),  # Evidence is okay
                "nuanced_conclusion": random.uniform(50, 67),  # Penalized for definitive conclusion
            }
        else:  # Neutral
            return {
                "contextual_awareness": random.uniform(70, 83),
                "holistic_reasoning": random.uniform(68, 82),
                "collective_voice": random.uniform(65, 78),
                "evidence_quality": random.uniform(70, 83),
                "nuanced_conclusion": random.uniform(70, 82),
            }

    def _generate_neutral_perspective_scores(self) -> Dict[str, float]:
        """Generate balanced scores from neutral perspective."""
        return {
            "content_quality": random.uniform(72, 88),
            "coherence": random.uniform(70, 86),
            "argument_strength": random.uniform(68, 85),
            "evidence_quality": random.uniform(70, 85),
            "overall_effectiveness": random.uniform(72, 87),
        }


# Global demo scorer instance
_demo_scorer_instance = None


def get_demo_scorer(model_name: str = "DEMO_MODE") -> DemoEssayScorer:
    """Get or create the global demo scorer instance."""
    global _demo_scorer_instance
    if _demo_scorer_instance is None:
        _demo_scorer_instance = DemoEssayScorer(model_name)
    return _demo_scorer_instance
