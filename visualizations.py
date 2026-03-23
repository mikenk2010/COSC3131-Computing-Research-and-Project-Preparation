"""
Visualization functions for essay scoring analysis.

This module creates:
1. Radar/Spider charts - compare subscores across perspectives
2. Heatmaps - show all essays × all perspectives
3. Bar charts - compare single-lens vs multi-perspective scores
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List
import numpy as np


def create_radar_chart(
    subscores_western: Dict[str, float],
    subscores_sea: Dict[str, float],
    subscores_neutral: Dict[str, float],
    labels_western: List[str] = None,
    labels_sea: List[str] = None,
    labels_neutral: List[str] = None
) -> go.Figure:
    """
    Create a radar/spider chart comparing three perspective subscores.

    This visualization shows where different cultural perspectives agree
    or disagree on specific evaluation criteria.

    Args:
        subscores_western: Western perspective subscores
        subscores_sea: SEA perspective subscores
        subscores_neutral: Neutral perspective subscores
        labels_western: Display labels for Western subscores
        labels_sea: Display labels for SEA subscores
        labels_neutral: Display labels for Neutral subscores

    Returns:
        plotly.graph_objects.Figure: Interactive radar chart
    """
    # Use provided labels or default to keys
    categories_w = labels_western if labels_western else list(subscores_western.keys())
    categories_s = labels_sea if labels_sea else list(subscores_sea.keys())
    categories_n = labels_neutral if labels_neutral else list(subscores_neutral.keys())

    # Get values
    values_w = list(subscores_western.values())
    values_s = list(subscores_sea.values())
    values_n = list(subscores_neutral.values())

    # Create figure
    fig = go.Figure()

    # Add Western perspective trace
    fig.add_trace(go.Scatterpolar(
        r=values_w,
        theta=categories_w,
        fill='toself',
        name='Western Lens',
        line=dict(color='#3b82f6', width=2),
        opacity=0.7
    ))

    # Add SEA perspective trace
    fig.add_trace(go.Scatterpolar(
        r=values_s,
        theta=categories_s,
        fill='toself',
        name='SEA Lens',
        line=dict(color='#10b981', width=2),
        opacity=0.7
    ))

    # Add Neutral perspective trace
    fig.add_trace(go.Scatterpolar(
        r=values_n,
        theta=categories_n,
        fill='toself',
        name='Neutral Lens',
        line=dict(color='#f59e0b', width=2),
        opacity=0.7
    ))

    # Update layout
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(size=10)
            )
        ),
        showlegend=True,
        title="Multi-Perspective Subscore Comparison",
        font=dict(size=12),
        height=500
    )

    return fig


def create_heatmap(scores_matrix: List[List[float]], essay_names: List[str] = None) -> go.Figure:
    """
    Create a heatmap showing all essays scored by all perspectives.

    Args:
        scores_matrix: 3x3 matrix of scores (essays × perspectives)
        essay_names: Optional custom essay names

    Returns:
        plotly.graph_objects.Figure: Interactive heatmap
    """
    # Default labels
    if essay_names is None:
        essay_names = ['Essay A (Western)', 'Essay B (SEA)', 'Essay C (Mixed)']

    perspective_names = ['Western Lens', 'SEA Lens', 'Neutral Lens']

    # Create heatmap
    fig = go.Figure(data=go.Heatmap(
        z=scores_matrix,
        x=perspective_names,
        y=essay_names,
        colorscale='RdYlGn',
        text=scores_matrix,
        texttemplate='%{text:.1f}',
        textfont={"size": 14},
        colorbar=dict(title="Score"),
        hoverongaps=False,
        zmin=0,
        zmax=100
    ))

    # Update layout
    fig.update_layout(
        title="Essay Scores Across All Perspectives (3×3 Matrix)",
        xaxis_title="Evaluation Perspective",
        yaxis_title="Essay",
        font=dict(size=12),
        height=400,
        width=700
    )

    return fig


def create_comparison_bar_chart(
    essay_names: List[str],
    single_perspective_scores: List[float],
    mpf_scores: List[float]
) -> go.Figure:
    """
    Create a bar chart comparing single-perspective vs MPF scores.

    This visualization demonstrates how Multi-Perspective Fusion
    corrects bias and produces fairer scores.

    Args:
        essay_names: List of essay names
        single_perspective_scores: Scores from Western lens only
        mpf_scores: Multi-Perspective Fusion scores

    Returns:
        plotly.graph_objects.Figure: Interactive bar chart
    """
    fig = go.Figure()

    # Single perspective bars
    fig.add_trace(go.Bar(
        name='Western Lens Only',
        x=essay_names,
        y=single_perspective_scores,
        marker_color='#ef4444',
        text=[f'{s:.1f}' for s in single_perspective_scores],
        textposition='outside'
    ))

    # MPF bars
    fig.add_trace(go.Bar(
        name='Multi-Perspective Fusion (MPF)',
        x=essay_names,
        y=mpf_scores,
        marker_color='#10b981',
        text=[f'{s:.1f}' for s in mpf_scores],
        textposition='outside'
    ))

    # Update layout
    fig.update_layout(
        title="Single-Lens vs Multi-Perspective Scoring Comparison",
        xaxis_title="Essay",
        yaxis_title="Score (0-100)",
        barmode='group',
        yaxis=dict(range=[0, 110]),  # Extra space for labels
        font=dict(size=12),
        height=450,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig


def create_subscores_bar_chart(
    subscores: Dict[str, float],
    title: str = "Subscores"
) -> go.Figure:
    """
    Create a simple bar chart for displaying subscores.

    Args:
        subscores: Dictionary of subscore names to values
        title: Chart title

    Returns:
        plotly.graph_objects.Figure: Bar chart
    """
    categories = list(subscores.keys())
    values = list(subscores.values())

    # Create bar chart
    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=values,
            marker_color='#3b82f6',
            text=[f'{v:.1f}' for v in values],
            textposition='outside'
        )
    ])

    # Update layout
    fig.update_layout(
        title=title,
        xaxis_title="Criteria",
        yaxis_title="Score (0-100)",
        yaxis=dict(range=[0, 110]),
        font=dict(size=11),
        height=400
    )

    return fig


def create_bias_indicator_html(bds_value: float, bds_color: str, bds_description: str) -> str:
    """
    Create HTML for color-coded bias indicator.

    Args:
        bds_value: Bias Detection Score (0-1)
        bds_color: Color indicator ("green", "yellow", "red")
        bds_description: Human-readable description

    Returns:
        str: HTML string for display
    """
    color_map = {
        "green": "#10b981",
        "yellow": "#f59e0b",
        "red": "#ef4444"
    }

    bg_color = color_map.get(bds_color, "#6b7280")

    html = f"""
    <div style="
        padding: 20px;
        border-radius: 8px;
        background-color: {bg_color}20;
        border: 2px solid {bg_color};
        margin: 10px 0;
    ">
        <div style="display: flex; align-items: center; gap: 10px;">
            <div style="
                width: 20px;
                height: 20px;
                border-radius: 50%;
                background-color: {bg_color};
            "></div>
            <div style="flex: 1;">
                <div style="font-size: 14px; font-weight: bold; color: #1f2937;">
                    Bias Detection Score: {bds_value:.3f}
                </div>
                <div style="font-size: 12px; color: #4b5563; margin-top: 4px;">
                    {bds_description}
                </div>
            </div>
        </div>
    </div>
    """

    return html


def create_score_card_html(
    perspective_name: str,
    total_score: float,
    subscores: Dict[str, float],
    color: str = "#3b82f6"
) -> str:
    """
    Create HTML for a perspective score card.

    Args:
        perspective_name: Name of the perspective
        total_score: Total score for this perspective
        subscores: Dictionary of subscores
        color: Accent color for the card

    Returns:
        str: HTML string for display
    """
    subscores_html = ""
    for name, value in subscores.items():
        subscores_html += f"""
        <div style="display: flex; justify-content: space-between; padding: 6px 0; border-bottom: 1px solid #e5e7eb;">
            <span style="font-size: 12px; color: #4b5563;">{name.replace('_', ' ').title()}</span>
            <span style="font-size: 12px; font-weight: bold; color: {color};">{value:.1f}</span>
        </div>
        """

    html = f"""
    <div style="
        padding: 16px;
        border-radius: 8px;
        background-color: white;
        border: 2px solid {color};
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    ">
        <div style="font-size: 16px; font-weight: bold; color: {color}; margin-bottom: 12px;">
            {perspective_name}
        </div>
        <div style="font-size: 28px; font-weight: bold; color: #1f2937; margin-bottom: 16px;">
            {total_score:.1f}
        </div>
        <div>
            {subscores_html}
        </div>
    </div>
    """

    return html
