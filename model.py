"""
LLM-based essay scoring engine.

This module handles:
1. Loading and caching the LLM model (optimized for Apple Silicon MPS)
2. Generating scores from different cultural perspectives
3. Robust JSON parsing with fallback mechanisms
"""

import json
import re
import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from typing import Dict, Optional, Tuple
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EssayScorer:
    """
    Singleton class for loading and using an LLM to score essays.
    Optimized for Apple Silicon with MPS backend.
    """

    _instance = None
    _model = None
    _tokenizer = None
    _device = None

    def __new__(cls, *args, **kwargs):
        """Singleton pattern - only one model instance in memory."""
        if cls._instance is None:
            cls._instance = super(EssayScorer, cls).__new__(cls)
        return cls._instance

    def __init__(self, model_name: str = "microsoft/Phi-3-mini-4k-instruct"):
        """
        Initialize the essay scorer with an LLM.

        Args:
            model_name: HuggingFace model identifier (default: Phi-3-mini, open-access)
        """
        if self._model is None:
            self.model_name = model_name
            self._load_model()

    def _load_model(self):
        """Load model and tokenizer with MPS optimization for Apple Silicon."""
        try:
            logger.info(f"Loading model: {self.model_name}")

            # Get HuggingFace token from environment
            hf_token = os.getenv("HUGGINGFACE_TOKEN")
            if hf_token:
                logger.info("Using HuggingFace token from environment")
            else:
                logger.warning("No HuggingFace token found - some models may not be accessible")

            # Determine device (MPS for Apple Silicon, CUDA for NVIDIA, CPU fallback)
            # TEMPORARY: Force CPU mode for troubleshooting
            self._device = torch.device("cpu")
            logger.info("Using CPU mode (MPS disabled for troubleshooting)")

            # if torch.backends.mps.is_available():
            #     self._device = torch.device("mps")
            #     logger.info("Using Apple Silicon MPS backend")
            # elif torch.cuda.is_available():
            #     self._device = torch.device("cuda")
            #     logger.info("Using NVIDIA CUDA backend")
            # else:
            #     self._device = torch.device("cpu")
            #     logger.info("Using CPU (this will be slow)")

            # Load tokenizer with token
            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                token=hf_token
            )

            # Load model with appropriate dtype and token
            self._model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self._device != torch.device("cpu") else torch.float32,
                device_map="auto" if self._device == torch.device("cuda") else None,
                low_cpu_mem_usage=True,
                token=hf_token
            )

            # Move to device if not using device_map
            if self._device != torch.device("cuda"):
                self._model = self._model.to(self._device)

            self._model.eval()
            logger.info("Model loaded successfully")

        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise

    def score_essay(
        self,
        essay_text: str,
        perspective_prompt: str,
        max_retries: int = 3
    ) -> Tuple[Dict[str, float], float]:
        """
        Score an essay using a specific cultural perspective.

        Args:
            essay_text: The essay to evaluate
            perspective_prompt: The evaluation perspective prompt
            max_retries: Maximum number of retry attempts

        Returns:
            tuple: (subscores_dict, total_score)
                subscores_dict: Dictionary of subscore names to values (0-100)
                total_score: Average of all subscores (0-100)
        """
        for attempt in range(max_retries):
            try:
                # Generate scores from LLM
                llm_output = self._generate_scores(essay_text, perspective_prompt)

                # Parse JSON output with fallback
                subscores = self._parse_scores_robust(llm_output)

                if subscores:
                    # Calculate total score
                    total_score = sum(subscores.values()) / len(subscores)
                    logger.info(f"Successfully scored essay (attempt {attempt + 1})")
                    return subscores, total_score

                logger.warning(f"Failed to parse scores on attempt {attempt + 1}")

            except Exception as e:
                logger.error(f"Error scoring essay (attempt {attempt + 1}): {e}")

        # If all retries fail, return default scores
        logger.error("All retry attempts failed, returning default scores")
        return self._get_default_scores(), 50.0

    def _generate_scores(self, essay_text: str, perspective_prompt: str) -> str:
        """
        Generate scores using the LLM.

        Args:
            essay_text: The essay to evaluate
            perspective_prompt: The evaluation perspective

        Returns:
            str: Raw LLM output
        """
        # Construct full prompt
        full_prompt = perspective_prompt + "\n" + essay_text

        # Tokenize input
        inputs = self._tokenizer(
            full_prompt,
            return_tensors="pt",
            max_length=2048,
            truncation=True
        ).to(self._device)

        # Generate response
        with torch.no_grad():
            outputs = self._model.generate(
                **inputs,
                max_new_tokens=256,
                temperature=0.3,  # Low temperature for consistency
                do_sample=True,
                top_p=0.9,
                pad_token_id=self._tokenizer.eos_token_id
            )

        # Decode output
        response = self._tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Extract only the generated part (after the prompt)
        generated_text = response[len(full_prompt):].strip()

        return generated_text

    def _parse_scores_robust(self, llm_output: str) -> Optional[Dict[str, float]]:
        """
        Parse scores from LLM output with multiple fallback strategies.

        Strategy 1: Try to parse as JSON
        Strategy 2: Extract JSON from text using regex
        Strategy 3: Extract individual scores using regex patterns

        Args:
            llm_output: Raw LLM output text

        Returns:
            dict: Dictionary of subscore names to values, or None if parsing fails
        """
        # Strategy 1: Direct JSON parsing
        try:
            # Find JSON object in the output
            json_match = re.search(r'\{[^{}]*\}', llm_output)
            if json_match:
                json_str = json_match.group(0)
                scores = json.loads(json_str)
                if self._validate_scores(scores):
                    return scores
        except json.JSONDecodeError:
            pass

        # Strategy 2: Extract scores using regex patterns
        # Look for common score field names
        score_patterns = [
            # Western perspective
            r'"?thesis_clarity"?\s*:\s*(\d+)',
            r'"?logical_structure"?\s*:\s*(\d+)',
            r'"?assertiveness"?\s*:\s*(\d+)',
            r'"?evidence_quality"?\s*:\s*(\d+)',
            r'"?conclusion_strength"?\s*:\s*(\d+)',
            # SEA perspective
            r'"?contextual_awareness"?\s*:\s*(\d+)',
            r'"?holistic_reasoning"?\s*:\s*(\d+)',
            r'"?collective_voice"?\s*:\s*(\d+)',
            r'"?nuanced_conclusion"?\s*:\s*(\d+)',
            # Neutral perspective
            r'"?content_quality"?\s*:\s*(\d+)',
            r'"?coherence"?\s*:\s*(\d+)',
            r'"?argument_strength"?\s*:\s*(\d+)',
            r'"?overall_effectiveness"?\s*:\s*(\d+)',
        ]

        extracted_scores = {}
        for pattern in score_patterns:
            match = re.search(pattern, llm_output, re.IGNORECASE)
            if match:
                field_name = re.search(r'"?(\w+)"?\s*:', pattern).group(1)
                score_value = int(match.group(1))
                # Clamp to valid range
                score_value = max(0, min(100, score_value))
                extracted_scores[field_name] = float(score_value)

        if len(extracted_scores) >= 3:  # At least 3 scores found
            return extracted_scores

        # Strategy 3: Look for any numbers in the output
        numbers = re.findall(r'\b(\d{1,3})\b', llm_output)
        if len(numbers) >= 5:
            # Use first 5 numbers as scores
            default_keys = ["score_1", "score_2", "score_3", "score_4", "score_5"]
            scores = {}
            for i, num in enumerate(numbers[:5]):
                score = int(num)
                if 0 <= score <= 100:
                    scores[default_keys[i]] = float(score)
            if len(scores) >= 5:
                return scores

        logger.warning(f"Could not parse scores from output: {llm_output[:200]}")
        return None

    def _validate_scores(self, scores: Dict) -> bool:
        """
        Validate that scores dictionary is well-formed.

        Args:
            scores: Dictionary to validate

        Returns:
            bool: True if valid, False otherwise
        """
        if not isinstance(scores, dict):
            return False
        if len(scores) < 3:  # Need at least 3 subscores
            return False
        for key, value in scores.items():
            if not isinstance(value, (int, float)):
                return False
            if value < 0 or value > 100:
                return False
        return True

    def _get_default_scores(self) -> Dict[str, float]:
        """
        Get default scores when parsing fails.

        Returns:
            dict: Default scores (all 50.0)
        """
        return {
            "score_1": 50.0,
            "score_2": 50.0,
            "score_3": 50.0,
            "score_4": 50.0,
            "score_5": 50.0
        }


# Global scorer instance (singleton)
_scorer_instance = None


def get_scorer(model_name: str = "microsoft/Phi-3-mini-4k-instruct") -> EssayScorer:
    """
    Get or create the global EssayScorer instance.

    Args:
        model_name: HuggingFace model identifier (default: Phi-3-mini, open-access)

    Returns:
        EssayScorer: The global scorer instance
    """
    global _scorer_instance
    if _scorer_instance is None:
        _scorer_instance = EssayScorer(model_name)
    return _scorer_instance
