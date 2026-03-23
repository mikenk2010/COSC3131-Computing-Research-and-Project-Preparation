"""
Main Gradio application for Cultural Bias Detection in Essay Evaluation.

Author: Bao Nguyen (s4139514@rmit.edu.vn)
Institution: RMIT University Vietnam - South Campus
Course: COSC3131 - Computing Research and Project Preparation
Year: 2026

This interactive demo shows:
1. Tab 1: The Problem - Single perspective bias
2. Tab 2: The Solution - Multi-perspective fusion
3. Tab 3: Comparison - Full analysis dashboard
"""

import gradio as gr
import numpy as np
from typing import Tuple, List

# Import project modules
from essays import ESSAYS, get_essay
from perspectives import (
    get_perspective_prompt,
    get_subscore_labels,
    PERSPECTIVES
)
from model import get_scorer
from metrics import (
    calculate_bds,
    calculate_jsd,
    calculate_mpf,
    calculate_total_score,
    get_bds_interpretation,
    get_bds_color,
    get_jsd_interpretation,
    analyze_score_distribution
)
from visualizations import (
    create_radar_chart,
    create_heatmap,
    create_comparison_bar_chart,
    create_subscores_bar_chart,
    create_bias_indicator_html,
    create_score_card_html
)

# Initialize scorer (loads model into memory)
print("="*60)
print("🎭 DEMO MODE ACTIVE - No model download required!")
print("="*60)
print("Using mock scorer for instant testing...")
print()

# DEMO MODE: Use mock scorer (no download required)
from model_demo import get_demo_scorer
scorer = get_demo_scorer()

# To use real LLM models instead, uncomment one of these:
# from model import get_scorer  # Import real model loader
# scorer = get_scorer("TinyLlama/TinyLlama-1.1B-Chat-v1.0")  # ~500MB download
# scorer = get_scorer("microsoft/Phi-3-mini-4k-instruct")  # ~2.4GB download
# scorer = get_scorer("meta-llama/Llama-3.2-3B-Instruct")  # Requires Meta approval

print("✅ Demo scorer ready! App starting...")
print("="*60)
print()


# ============================================================================
# TAB 1: Single Perspective Scoring (Demonstrates the Problem)
# ============================================================================

def score_single_perspective(essay_choice: str, custom_essay: str) -> Tuple:
    """
    Score essay with Western lens only - demonstrates cultural bias.

    Args:
        essay_choice: Selected preset essay
        custom_essay: Custom essay text (overrides preset if provided)

    Returns:
        tuple: (total_score, subscores_json, bar_chart)
    """
    # Get essay text
    if custom_essay.strip():
        essay_text = custom_essay
    else:
        essay_text = get_essay(essay_choice)

    if not essay_text:
        return 0.0, {}, None

    # Score with Western perspective only
    western_prompt = get_perspective_prompt("Western")
    subscores, total = scorer.score_essay(essay_text, western_prompt)

    # Create visualization
    labels = get_subscore_labels("Western")
    chart = create_subscores_bar_chart(
        subscores,
        title="Western Perspective Subscores"
    )

    return total, subscores, chart


# ============================================================================
# TAB 2: Multi-Perspective Scoring (Demonstrates the Solution)
# ============================================================================

def score_multi_perspective(
    essay_choice: str,
    custom_essay: str,
    w_western: float,
    w_sea: float,
    w_neutral: float
) -> Tuple:
    """
    Score essay from all three perspectives and compute bias metrics.

    Args:
        essay_choice: Selected preset essay
        custom_essay: Custom essay text
        w_western: Weight for Western perspective
        w_sea: Weight for SEA perspective
        w_neutral: Weight for Neutral perspective

    Returns:
        tuple: (western_score, sea_score, neutral_score, bds, bds_html, jsd,
                jsd_desc, mpf_score, radar_chart)
    """
    # Get essay text
    if custom_essay.strip():
        essay_text = custom_essay
    else:
        essay_text = get_essay(essay_choice)

    if not essay_text:
        return 0.0, 0.0, 0.0, 0.0, "", 0.0, "", 0.0, None

    # Score from all three perspectives
    western_prompt = get_perspective_prompt("Western")
    sea_prompt = get_perspective_prompt("SEA")
    neutral_prompt = get_perspective_prompt("Neutral")

    subscores_w, total_w = scorer.score_essay(essay_text, western_prompt)
    subscores_s, total_s = scorer.score_essay(essay_text, sea_prompt)
    subscores_n, total_n = scorer.score_essay(essay_text, neutral_prompt)

    # Calculate bias metrics
    bds = calculate_bds(total_w, total_s)
    bds_severity, bds_desc = get_bds_interpretation(bds)
    bds_color = get_bds_color(bds)
    bds_html = create_bias_indicator_html(bds, bds_color, bds_desc)

    jsd = calculate_jsd(subscores_w, subscores_s, subscores_n)
    jsd_desc = get_jsd_interpretation(jsd)

    # Calculate MPF score
    mpf_score = calculate_mpf(total_w, total_s, total_n, w_western, w_sea, w_neutral)

    # Create radar chart
    labels_w = get_subscore_labels("Western")
    labels_s = get_subscore_labels("SEA")
    labels_n = get_subscore_labels("Neutral")

    radar = create_radar_chart(
        subscores_w, subscores_s, subscores_n,
        labels_w, labels_s, labels_n
    )

    return (
        total_w, total_s, total_n,
        bds, bds_html,
        jsd, jsd_desc,
        mpf_score,
        radar
    )


# ============================================================================
# TAB 3: Comparison Dashboard (Complete Analysis)
# ============================================================================

def run_complete_analysis() -> Tuple:
    """
    Score all 3 essays with all 3 perspectives for comprehensive analysis.

    Returns:
        tuple: (heatmap, comparison_chart, analysis_text)
    """
    # Score all essays with all perspectives
    essay_names = list(ESSAYS.keys())
    perspectives = ["Western", "SEA", "Neutral"]

    scores_matrix = []

    for essay_name in essay_names:
        essay_text = get_essay(essay_name)
        row = []

        for perspective in perspectives:
            prompt = get_perspective_prompt(perspective)
            _, total = scorer.score_essay(essay_text, prompt)
            row.append(total)

        scores_matrix.append(row)

    # Create heatmap
    heatmap = create_heatmap(scores_matrix, essay_names)

    # Calculate MPF scores for each essay
    mpf_scores = []
    for row in scores_matrix:
        mpf = calculate_mpf(row[0], row[1], row[2])
        mpf_scores.append(mpf)

    # Western-only scores
    western_only_scores = [row[0] for row in scores_matrix]

    # Create comparison bar chart
    comparison = create_comparison_bar_chart(
        essay_names,
        western_only_scores,
        mpf_scores
    )

    # Generate analysis text
    analysis_md = f"""
## Analysis Results

### Essay Scores (Western Lens Only)
- **Essay A (Western)**: {western_only_scores[0]:.1f}
- **Essay B (SEA)**: {western_only_scores[1]:.1f}
- **Essay C (Mixed)**: {western_only_scores[2]:.1f}

### Multi-Perspective Fusion (MPF) Scores
- **Essay A (Western)**: {mpf_scores[0]:.1f}
- **Essay B (SEA)**: {mpf_scores[1]:.1f}
- **Essay C (Mixed)**: {mpf_scores[2]:.1f}

### Key Insights

**Bias Detected:**
- Essay B (SEA style) scored **{western_only_scores[1]:.1f}** with Western lens alone
- This represents a **{western_only_scores[0] - western_only_scores[1]:.1f} point penalty** compared to Essay A
- BDS = {abs(western_only_scores[0] - western_only_scores[1]) / 100:.3f}

**After MPF Correction:**
- Essay B improved to **{mpf_scores[1]:.1f}** (gain of **{mpf_scores[1] - western_only_scores[1]:.1f} points**)
- Scores are now more equitable across all writing styles
- Cultural bias has been mitigated

This demonstrates that **single-perspective evaluation systematically disadvantages
non-Western writing styles**, while **Multi-Perspective Fusion creates fairer outcomes**.
"""

    return heatmap, comparison, analysis_md


# ============================================================================
# Gradio Interface
# ============================================================================

# Custom CSS for better styling
custom_css = """
.gradio-container {
    font-family: 'Inter', sans-serif;
}
.gr-button-primary {
    background: linear-gradient(90deg, #3b82f6, #2563eb) !important;
    border: none !important;
}
"""

# Create Gradio interface
with gr.Blocks(css=custom_css, title="Cultural Bias in Essay Evaluation") as demo:

    # Header
    gr.Markdown("""
    # 🎓 LLM-Driven Cultural Bias Detection in Essay Evaluation

    **Thesis Demonstration:** How automated essay scoring exhibits cultural bias
    and how Multi-Perspective Fusion (MPF) creates fairer evaluations.

    ---
    """)

    # ========================================================================
    # TAB 1: Single Perspective (The Problem)
    # ========================================================================
    with gr.Tab("📊 Single Perspective Scoring"):
        gr.Markdown("""
        ## Demonstrates the Problem: Cultural Bias

        Score essays using **only the Western academic lens**. Notice how
        Essay B (Southeast Asian style) receives lower scores despite similar
        content quality.
        """)

        with gr.Row():
            with gr.Column(scale=1):
                essay_dropdown_1 = gr.Dropdown(
                    choices=list(ESSAYS.keys()),
                    value=list(ESSAYS.keys())[0],
                    label="Select Essay"
                )
                custom_input_1 = gr.Textbox(
                    label="Or paste custom essay (overrides selection)",
                    lines=10,
                    placeholder="Paste your essay here..."
                )
                score_btn_1 = gr.Button("Score with Western Lens Only", variant="primary")

            with gr.Column(scale=1):
                total_output_1 = gr.Number(label="Total Score (0-100)")
                subscores_output_1 = gr.JSON(label="Subscores Breakdown")
                chart_output_1 = gr.Plot(label="Subscore Visualization")

        gr.Markdown("""
        **💡 Notice:** When you score Essay B (SEA style), it receives significantly
        lower scores on criteria like "Thesis Clarity" and "Assertiveness" — not
        because of poor content, but due to cultural writing conventions.
        """)

        # Connect button
        score_btn_1.click(
            fn=score_single_perspective,
            inputs=[essay_dropdown_1, custom_input_1],
            outputs=[total_output_1, subscores_output_1, chart_output_1]
        )

    # ========================================================================
    # TAB 2: Multi-Perspective (The Solution)
    # ========================================================================
    with gr.Tab("✨ Multi-Perspective Scoring"):
        gr.Markdown("""
        ## The Solution: Multi-Perspective Fusion

        Score essays from **all three cultural perspectives** simultaneously.
        Detect bias and compute a **fairer fused score** using MPF.
        """)

        with gr.Row():
            with gr.Column(scale=1):
                essay_dropdown_2 = gr.Dropdown(
                    choices=list(ESSAYS.keys()),
                    value=list(ESSAYS.keys())[1],  # Default to Essay B
                    label="Select Essay"
                )
                custom_input_2 = gr.Textbox(
                    label="Or paste custom essay",
                    lines=8,
                    placeholder="Paste your essay here..."
                )
                score_btn_2 = gr.Button("Score from All 3 Perspectives", variant="primary")

                gr.Markdown("### Adjust Perspective Weights")
                w_western_slider = gr.Slider(0, 1, 0.33, label="Western Weight", step=0.01)
                w_sea_slider = gr.Slider(0, 1, 0.33, label="SEA Weight", step=0.01)
                w_neutral_slider = gr.Slider(0, 1, 0.34, label="Neutral Weight", step=0.01)

        with gr.Column(scale=2):
            gr.Markdown("### Perspective Scores")
            with gr.Row():
                western_score_out = gr.Number(label="Western Lens")
                sea_score_out = gr.Number(label="SEA Lens")
                neutral_score_out = gr.Number(label="Neutral Lens")

            gr.Markdown("### Bias Detection")
            bds_output = gr.Number(label="Bias Detection Score (BDS)")
            bds_indicator = gr.HTML(label="BDS Interpretation")

            gr.Markdown("### Perspective Disagreement")
            jsd_output = gr.Number(label="Jensen-Shannon Divergence (JSD)")
            jsd_desc_output = gr.Textbox(label="JSD Interpretation")

            gr.Markdown("### Fair Fused Score")
            mpf_output = gr.Number(label="Multi-Perspective Fusion Score")

            radar_output = gr.Plot(label="Subscore Comparison (Radar Chart)")

        # Connect button
        score_btn_2.click(
            fn=score_multi_perspective,
            inputs=[
                essay_dropdown_2, custom_input_2,
                w_western_slider, w_sea_slider, w_neutral_slider
            ],
            outputs=[
                western_score_out, sea_score_out, neutral_score_out,
                bds_output, bds_indicator,
                jsd_output, jsd_desc_output,
                mpf_output,
                radar_output
            ]
        )

    # ========================================================================
    # TAB 3: Comparison Dashboard
    # ========================================================================
    with gr.Tab("📈 Comparison Dashboard"):
        gr.Markdown("""
        ## Complete Analysis: All Essays × All Perspectives

        Run a comprehensive analysis scoring all 3 essays with all 3 perspectives.
        See the **full bias pattern** and how MPF corrects it.
        """)

        run_all_btn = gr.Button("Run Complete Analysis", variant="primary", size="lg")

        with gr.Row():
            heatmap_output = gr.Plot(label="Heatmap: Essays × Perspectives")
            comparison_output = gr.Plot(label="Before/After MPF Comparison")

        analysis_output = gr.Markdown(label="Analysis Summary")

        # Connect button
        run_all_btn.click(
            fn=run_complete_analysis,
            inputs=[],
            outputs=[heatmap_output, comparison_output, analysis_output]
        )

    # ========================================================================
    # How It Works Section
    # ========================================================================
    with gr.Accordion("ℹ️ How It Works - The Math Behind Fairness", open=False):
        gr.Markdown("""
        ## Mathematical Framework

        ### 1. Bias Detection Score (BDS)

        ```
        BDS = |Score_Western - Score_SEA| / 100
        ```

        **Interpretation:**
        - BDS < 0.15: Low bias (acceptable variation)
        - BDS 0.15-0.30: Significant bias detected
        - BDS > 0.30: Severe cultural penalty

        ### 2. Multi-Perspective Fusion (MPF)

        ```
        FairScore = w₁ × Western + w₂ × SEA + w₃ × Neutral
        ```

        **Default weights:** w₁ = 0.33, w₂ = 0.33, w₃ = 0.34

        By combining all perspectives, MPF produces a score that doesn't
        unfairly penalize any cultural writing style.

        ### 3. Jensen-Shannon Divergence (JSD)

        JSD measures how much the three perspective **subscore distributions** disagree.

        **Interpretation:**
        - JSD ≈ 0: Perspectives agree → likely fair essay
        - JSD high: Perspectives disagree → cultural bias present

        ### Why This Matters

        Traditional automated essay scoring systems use a **single cultural lens**
        (usually Western), which systematically disadvantages students who write in
        other legitimate academic traditions. MPF creates **fairer, more equitable**
        evaluations by respecting diverse rhetorical conventions.

        ### Technical Implementation

        - **Model:** LLaMA 3.2-3B-Instruct
        - **Backend:** Apple Silicon MPS / CUDA / CPU
        - **Framework:** Gradio + Plotly + PyTorch
        """)

    # Footer
    gr.Markdown("""
    ---
    **Thesis Project:** LLM-Driven Cultural Bias Detection in Educational Assessment

    **Author:** Bao Nguyen (s4139514@rmit.edu.vn)
    **Institution:** RMIT University Vietnam - South Campus
    **Course:** COSC3131 - Computing Research and Project Preparation
    **GitHub:** [mikenk2010](https://github.com/mikenk2010)

    Built with Gradio, PyTorch, and Plotly | Optimized for Apple Silicon
    """)

# Launch the app
if __name__ == "__main__":
    demo.launch(
        share=False,
        server_name="127.0.0.1",
        server_port=7860,
        show_error=True
    )
