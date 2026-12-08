"""Plotly visualization helpers for dashboards and ML evaluation."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    color: str | None = None,
) -> go.Figure:
    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        title=title,
        template="plotly_white",
        color_discrete_sequence=["#2563EB", "#6366F1", "#0EA5E9", "#10B981"],
    )
    fig.update_layout(margin=dict(l=20, r=20, t=45, b=20), height=340)
    return fig


def pie_chart(
    df: pd.DataFrame,
    names: str,
    values: str,
    title: str,
) -> go.Figure:
    fig = px.pie(
        df,
        names=names,
        values=values,
        title=title,
        hole=0.45,
        template="plotly_white",
        color_discrete_sequence=["#2563EB", "#6366F1", "#10B981", "#F59E0B", "#EF4444", "#06B6D4"],
    )
    fig.update_layout(margin=dict(l=20, r=20, t=45, b=20), height=340)
    return fig


def confusion_matrix_heatmap(matrix: list[list[Any]], labels: list[str] | None = None) -> go.Figure:
    """Render an interactive Plotly confusion matrix heatmap."""
    z = matrix
    if not labels:
        labels = [f"Class {i}" for i in range(len(z))]
    fig = px.imshow(
        z,
        x=labels,
        y=labels,
        text_auto=True,
        color_continuous_scale="Blues",
        title="Confusion Matrix",
    )
    fig.update_layout(
        xaxis_title="Predicted",
        yaxis_title="Actual",
        margin=dict(l=20, r=20, t=45, b=20),
        height=360,
    )
    return fig
