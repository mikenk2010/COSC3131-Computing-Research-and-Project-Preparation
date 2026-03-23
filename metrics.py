"""
Mathematical metrics for bias detection and mitigation.

This module implements:
1. Bias Detection Score (BDS) - quantifies scoring discrepancy between perspectives
2. Multi-Perspective Fusion (MPF) - weighted average for fair scoring
3. Jensen-Shannon Divergence (JSD) - measures perspective disagreement
"""

import numpy as np
from scipy.spatial.distance import jensenshannon
from typing import Dict, List, Tuple


def calculate_total_score(subscores: Dict[str, float]) -> float:
    """
    Calculate total score as the average of all subscores.

    Args:
        subscores: Dictionary of subscore names to values (0-100)

    Returns:
        float: Average score (0-100)
    """
    if not subscores:
        return 0.0
    return sum(subscores.values()) / len(subscores)


def calculate_bds(western_score: float, sea_score: float) -> float:
    """
    Calculate Bias Detection Score (BDS).

    BDS measures the absolute difference between Western and Southeast Asian
    perspective scores, normalized to 0-1 scale.

    Interpretation:
    - BDS < 0.15: Low bias (acceptable variation)
    - BDS 0.15-0.30: Significant bias detected
    - BDS > 0.30: Severe bias (cultural penalty evident)

    Args:
        western_score: Total score from Western perspective (0-100)
        sea_score: Total score from SEA perspective (0-100)

    Returns:
        float: BDS value (0-1), where higher = more bias
    """
    return abs(western_score - sea_score) / 100.0


def get_bds_interpretation(bds: float) -> Tuple[str, str]:
    """
    Get human-readable interpretation of BDS value.

    Args:
        bds: Bias Detection Score (0-1)

    Returns:
        tuple: (severity_level, description)
            severity_level: "low", "significant", or "severe"
            description: Human-readable explanation
    """
    if bds < 0.15:
        return ("low", "Low bias - acceptable variation between perspectives")
    elif bds < 0.30:
        return ("significant", "Significant bias detected - cultural perspective affecting score")
    else:
        return ("severe", "Severe bias - essay being culturally penalized")


def get_bds_color(bds: float) -> str:
    """
    Get color indicator for BDS value (for UI display).

    Args:
        bds: Bias Detection Score (0-1)

    Returns:
        str: Color name ("green", "yellow", or "red")
    """
    if bds < 0.15:
        return "green"
    elif bds < 0.30:
        return "yellow"
    else:
        return "red"


def calculate_mpf(
    western_score: float,
    sea_score: float,
    neutral_score: float,
    w_western: float = 0.33,
    w_sea: float = 0.33,
    w_neutral: float = 0.34
) -> float:
    """
    Calculate Multi-Perspective Fusion (MPF) score.

    MPF combines scores from all three cultural perspectives using weighted
    averaging to produce a fairer composite score.

    Args:
        western_score: Total score from Western perspective (0-100)
        sea_score: Total score from SEA perspective (0-100)
        neutral_score: Total score from Neutral perspective (0-100)
        w_western: Weight for Western perspective (default 0.33)
        w_sea: Weight for SEA perspective (default 0.33)
        w_neutral: Weight for Neutral perspective (default 0.34)

    Returns:
        float: Fused fair score (0-100)
    """
    # Normalize weights to ensure they sum to 1
    total_weight = w_western + w_sea + w_neutral
    if total_weight == 0:
        total_weight = 1.0

    w_western_norm = w_western / total_weight
    w_sea_norm = w_sea / total_weight
    w_neutral_norm = w_neutral / total_weight

    return (
        w_western_norm * western_score +
        w_sea_norm * sea_score +
        w_neutral_norm * neutral_score
    )


def calculate_jsd(
    subscores_western: Dict[str, float],
    subscores_sea: Dict[str, float],
    subscores_neutral: Dict[str, float]
) -> float:
    """
    Calculate Jensen-Shannon Divergence (JSD) between perspective distributions.

    JSD measures how much the three perspectives disagree on the subscore
    distributions. It's calculated as the average of pairwise JSD values.

    Interpretation:
    - JSD ≈ 0: Perspectives agree (likely fair essay, no cultural bias)
    - JSD high: Perspectives disagree (likely cultural bias affecting evaluation)

    Args:
        subscores_western: Dictionary of Western perspective subscores
        subscores_sea: Dictionary of SEA perspective subscores
        subscores_neutral: Dictionary of Neutral perspective subscores

    Returns:
        float: JSD value (0-1), where higher = more disagreement
    """
    # Convert dictionaries to numpy arrays
    dist_w = np.array(list(subscores_western.values()), dtype=float)
    dist_s = np.array(list(subscores_sea.values()), dtype=float)
    dist_n = np.array(list(subscores_neutral.values()), dtype=float)

    # Handle edge case of all zeros
    if dist_w.sum() == 0:
        dist_w = np.ones_like(dist_w)
    if dist_s.sum() == 0:
        dist_s = np.ones_like(dist_s)
    if dist_n.sum() == 0:
        dist_n = np.ones_like(dist_n)

    # Normalize to probability distributions
    dist_w = dist_w / dist_w.sum()
    dist_s = dist_s / dist_s.sum()
    dist_n = dist_n / dist_n.sum()

    # Calculate pairwise JSD (squared for distance metric)
    jsd_ws = jensenshannon(dist_w, dist_s) ** 2
    jsd_wn = jensenshannon(dist_w, dist_n) ** 2
    jsd_sn = jensenshannon(dist_s, dist_n) ** 2

    # Return average pairwise JSD
    avg_jsd = (jsd_ws + jsd_wn + jsd_sn) / 3.0

    return float(avg_jsd)


def get_jsd_interpretation(jsd: float) -> str:
    """
    Get human-readable interpretation of JSD value.

    Args:
        jsd: Jensen-Shannon Divergence value (0-1)

    Returns:
        str: Human-readable description
    """
    if jsd < 0.05:
        return "Very low disagreement - perspectives highly aligned"
    elif jsd < 0.15:
        return "Low disagreement - perspectives mostly agree"
    elif jsd < 0.30:
        return "Moderate disagreement - some cultural bias may be present"
    else:
        return "High disagreement - significant cultural bias detected"


def analyze_score_distribution(
    western_total: float,
    sea_total: float,
    neutral_total: float,
    subscores_western: Dict[str, float],
    subscores_sea: Dict[str, float],
    subscores_neutral: Dict[str, float]
) -> Dict[str, any]:
    """
    Comprehensive analysis of score distribution across perspectives.

    Args:
        western_total: Total Western perspective score
        sea_total: Total SEA perspective score
        neutral_total: Total Neutral perspective score
        subscores_western: Western perspective subscores
        subscores_sea: SEA perspective subscores
        subscores_neutral: Neutral perspective subscores

    Returns:
        dict: Complete analysis including BDS, JSD, MPF, and interpretations
    """
    # Calculate metrics
    bds = calculate_bds(western_total, sea_total)
    jsd = calculate_jsd(subscores_western, subscores_sea, subscores_neutral)
    mpf_score = calculate_mpf(western_total, sea_total, neutral_total)

    # Get interpretations
    bds_severity, bds_desc = get_bds_interpretation(bds)
    bds_color = get_bds_color(bds)
    jsd_desc = get_jsd_interpretation(jsd)

    # Calculate score variance
    scores = [western_total, sea_total, neutral_total]
    score_variance = np.var(scores)
    score_std = np.std(scores)

    return {
        "bds": {
            "value": round(bds, 4),
            "severity": bds_severity,
            "description": bds_desc,
            "color": bds_color
        },
        "jsd": {
            "value": round(jsd, 4),
            "description": jsd_desc
        },
        "mpf": {
            "score": round(mpf_score, 2),
            "description": "Weighted fusion of all three perspectives"
        },
        "score_stats": {
            "mean": round(np.mean(scores), 2),
            "variance": round(score_variance, 2),
            "std_dev": round(score_std, 2),
            "min": round(min(scores), 2),
            "max": round(max(scores), 2),
            "range": round(max(scores) - min(scores), 2)
        }
    }
