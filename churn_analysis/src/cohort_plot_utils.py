"""Cohort analysis visualization utilities.

This module provides advanced cohort analysis visualizations combining
retention science with multi-population segmentation.
"""

from typing import List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plot_multi_population_retention_curves(
    df: pd.DataFrame,
    cohort_col: str,
    time_col: str,
    churn_col: str = "is_churn",
    population_col: str = "population",
    populations: Optional[List[str]] = None,
    cohorts: Optional[List[str]] = None,
    max_cohorts: int = 10,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1400, 500),
) -> go.Figure:
    """
    Creates retention curves for cohorts, faceted by population.

    Shows side-by-side retention curves (one subplot per population).

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe with cohort, time, and churn information
    cohort_col : str
        Column defining cohort (e.g., 'registration_month')
    time_col : str
        Column defining time since cohort start (e.g., 'months_since_registration')
    churn_col : str
        Column name for churn indicator (0 = active, 1 = churned)
    population_col : str
        Column name for population segments
    populations : list, optional
        List of populations to show
    cohorts : list, optional
        List of specific cohorts to plot. If None, shows recent cohorts
    max_cohorts : int
        Maximum number of cohorts to show if cohorts not specified
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Determine populations
    if populations is None:
        populations = sorted(df[population_col].dropna().unique())

    n_pops = len(populations)

    # Determine cohorts to plot
    if cohorts is None:
        all_cohorts = sorted(df[cohort_col].dropna().unique())
        cohorts = all_cohorts[-max_cohorts:]  # Take most recent

    # Create subplots
    fig = make_subplots(
        rows=1,
        cols=n_pops,
        subplot_titles=[f"<b>{pop}</b>" for pop in populations],
        horizontal_spacing=0.10,
    )

    # Color palette for cohorts
    colors = [
        "#1f77b4",
        "#ff7f0e",
        "#2ca02c",
        "#d62728",
        "#9467bd",
        "#8c564b",
        "#e377c2",
        "#7f7f7f",
        "#bcbd22",
        "#17becf",
    ]

    # Plot retention curves for each population
    for pop_idx, pop in enumerate(populations):
        df_pop = df[df[population_col] == pop]

        for cohort_idx, cohort in enumerate(cohorts):
            df_cohort = df_pop[df_pop[cohort_col] == cohort]

            if len(df_cohort) == 0:
                continue

            # Calculate retention rate per time period
            retention_by_time = (
                df_cohort.groupby(time_col)
                .agg({churn_col: lambda x: 1 - x.mean()})  # Retention = 1 - churn
                .reset_index()
            )
            retention_by_time.columns = [time_col, "retention_rate"]
            retention_by_time = retention_by_time.sort_values(time_col)

            # Add trace
            showlegend = pop_idx == 0  # Only show legend on first subplot

            fig.add_trace(
                go.Scatter(
                    x=retention_by_time[time_col],
                    y=retention_by_time["retention_rate"] * 100,
                    mode="lines+markers",
                    name=str(cohort),
                    line=dict(color=colors[cohort_idx % len(colors)], width=2),
                    marker=dict(size=6),
                    showlegend=showlegend,
                    hovertemplate=(
                        f"<b>Cohort:</b> {cohort}<br>"
                        f"<b>Time:</b> %{{x}}<br>"
                        "<b>Retention:</b> %{y:.1f}%<br>"
                        "<extra></extra>"
                    ),
                ),
                row=1,
                col=pop_idx + 1,
            )

    # Update layout
    if title is None:
        title = "<b>Retention Curves by Population</b>"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        template="plotly_white",
        hovermode="x unified",
        legend=dict(
            title="Cohort",
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.01,
        ),
    )

    # Update axes
    for i in range(1, n_pops + 1):
        fig.update_xaxes(
            title_text=time_col if i == 2 else "", row=1, col=i, showgrid=True
        )
        fig.update_yaxes(
            title_text="Retention Rate (%)" if i == 1 else "",
            row=1,
            col=i,
            range=[0, 105],
            showgrid=True,
        )

    return fig


def plot_cohort_heatmap(
    df: pd.DataFrame,
    cohort_col: str,
    time_col: str,
    churn_col: str = "is_churn",
    population_col: Optional[str] = None,
    population: Optional[str] = None,
    metric: str = "retention",
    min_sample_size: int = 30,
    cohort_order: Optional[List[str]] = None,
    time_order: Optional[List[str]] = None,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1000, 700),
) -> go.Figure:
    """
    Creates a cohort retention/churn heatmap (the classic cohort table).

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    cohort_col : str
        Column defining cohort
    time_col : str
        Column defining time periods
    churn_col : str
        Column name for churn indicator
    population_col : str, optional
        Column name for population segments
    population : str, optional
        Specific population to filter (if population_col provided)
    metric : str
        'retention' or 'churn'
    min_sample_size : int
        Minimum samples to show value
    cohort_order : list, optional
        Custom order for cohorts (e.g., ['<18', '18-25', ...])
    time_order : list, optional
        Custom order for time periods (e.g., ['0-1mo', '1-3mo', ...])
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Validate columns exist
    required_cols = [cohort_col, time_col, churn_col]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Missing required columns: {missing_cols}\n"
            f"Available columns: {list(df.columns)}"
        )

    # Filter by population if specified
    if population_col is not None and population is not None:
        if population_col not in df.columns:
            raise ValueError(
                f"Population column '{population_col}' not found in dataframe.\n"
                f"Available columns: {list(df.columns)}"
            )

        df = df[df[population_col] == population].copy()

        if len(df) == 0:
            raise ValueError(
                f"No data found for population '{population}'.\n"
                f"Check available populations in your data."
            )

    # Get unique cohorts and time periods
    if cohort_order is not None:
        available_cohorts = set(df[cohort_col].dropna().unique())
        cohorts = [c for c in cohort_order if c in available_cohorts]

        if len(cohorts) == 0:
            raise ValueError(
                f"None of the specified cohorts found in data.\n"
                f"Specified: {cohort_order}\n"
                f"Available: {sorted(available_cohorts)}"
            )
    else:
        cohorts = sorted(df[cohort_col].dropna().unique())

    if time_order is not None:
        available_periods = set(df[time_col].dropna().unique())
        time_periods = [t for t in time_order if t in available_periods]

        if len(time_periods) == 0:
            raise ValueError(
                f"None of the specified time periods found in data.\n"
                f"Specified: {time_order}\n"
                f"Available: {sorted(available_periods)}"
            )
    else:
        time_periods = sorted(df[time_col].dropna().unique())

    # Build matrix
    matrix = []
    annotations = []

    for cohort in cohorts:
        row = []
        row_annotations = []

        for period in time_periods:
            mask = (df[cohort_col] == cohort) & (df[time_col] == period)
            df_cell = df[mask]

            if len(df_cell) >= min_sample_size:
                if metric == "retention":
                    value = (1 - df_cell[churn_col].mean()) * 100
                else:  # churn
                    value = df_cell[churn_col].mean() * 100

                row.append(value)
                row_annotations.append(f"{value:.1f}%")
            else:
                row.append(np.nan)
                row_annotations.append("")

        matrix.append(row)
        annotations.append(row_annotations)

    # Create heatmap
    fig = go.Figure()

    colorscale = "RdYlGn" if metric == "retention" else "RdYlGn_r"

    fig.add_trace(
        go.Heatmap(
            z=matrix,
            x=[f"Period {p}" for p in time_periods],
            y=[str(c) for c in cohorts],
            text=annotations,
            texttemplate="%{text}",
            textfont={"size": 10},
            colorscale=colorscale,
            colorbar=dict(
                title=f"{metric.title()} Rate (%)",
                ticksuffix="%",
            ),
            hovertemplate=(
                "<b>Cohort:</b> %{y}<br>"
                "<b>Period:</b> %{x}<br>"
                f"<b>{metric.title()} Rate:</b> %{{z:.1f}}%<br>"
                "<extra></extra>"
            ),
        )
    )

    # Update layout
    if title is None:
        pop_str = f" ({population})" if population else ""
        title = f"<b>Cohort {metric.title()} Heatmap{pop_str}</b>"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        xaxis=dict(title=time_col.replace("_", " ").title(), side="bottom"),
        yaxis=dict(title=cohort_col.replace("_", " ").title()),
        template="plotly_white",
    )

    return fig


def plot_multi_population_cohort_delta(
    df: pd.DataFrame,
    cohort_col: str,
    time_col: str,
    churn_col: str = "is_churn",
    population_col: str = "population",
    baseline_population: str = "Shared",
    comparison_population: str = "Train_Only",
    cohort_order: Optional[List[str]] = None,
    time_order: Optional[List[str]] = None,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1400, 600),
) -> go.Figure:
    """
    Creates 3 side-by-side heatmaps: baseline, comparison, and differential.

    Shows cohort retention for two populations plus their difference.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    cohort_col : str
        Column defining cohort
    time_col : str
        Column defining time
    churn_col : str
        Column name for churn indicator
    population_col : str
        Column name for population segments
    baseline_population : str
        Reference population
    comparison_population : str
        Population to compare
    cohort_order : list, optional
        Custom order for cohorts (e.g., ['<18', '18-25', ...])
    time_order : list, optional
        Custom order for time periods (e.g., ['0-1mo', '1-3mo', ...])
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Validate columns exist
    required_cols = [cohort_col, time_col, churn_col, population_col]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Missing required columns: {missing_cols}\n"
            f"Available columns: {list(df.columns)}"
        )

    # Get unique cohorts and times
    if cohort_order is not None:
        available_cohorts = set(df[cohort_col].dropna().unique())
        cohorts = [c for c in cohort_order if c in available_cohorts]

        if len(cohorts) == 0:
            raise ValueError(
                f"None of the specified cohorts found in data.\n"
                f"Specified: {cohort_order}\n"
                f"Available: {sorted(available_cohorts)}"
            )
    else:
        cohorts = sorted(df[cohort_col].dropna().unique())

    if time_order is not None:
        available_periods = set(df[time_col].dropna().unique())
        time_periods = [t for t in time_order if t in available_periods]

        if len(time_periods) == 0:
            raise ValueError(
                f"None of the specified time periods found in data.\n"
                f"Specified: {time_order}\n"
                f"Available: {sorted(available_periods)}"
            )
    else:
        time_periods = sorted(df[time_col].dropna().unique())

    # Separate populations
    df_baseline = df[df[population_col] == baseline_population]
    df_comparison = df[df[population_col] == comparison_population]

    # Build matrices
    matrices = {"baseline": [], "comparison": [], "differential": []}

    for cohort in cohorts:
        baseline_row = []
        comparison_row = []
        diff_row = []

        for period in time_periods:
            # Baseline
            mask_base = (df_baseline[cohort_col] == cohort) & (
                df_baseline[time_col] == period
            )
            df_base_cell = df_baseline[mask_base]
            retention_base = (
                (1 - df_base_cell[churn_col].mean()) * 100
                if len(df_base_cell) > 0
                else np.nan
            )

            # Comparison
            mask_comp = (df_comparison[cohort_col] == cohort) & (
                df_comparison[time_col] == period
            )
            df_comp_cell = df_comparison[mask_comp]
            retention_comp = (
                (1 - df_comp_cell[churn_col].mean()) * 100
                if len(df_comp_cell) > 0
                else np.nan
            )

            baseline_row.append(retention_base)
            comparison_row.append(retention_comp)

            # Differential
            if not np.isnan(retention_base) and not np.isnan(retention_comp):
                diff_row.append(retention_comp - retention_base)
            else:
                diff_row.append(np.nan)

        matrices["baseline"].append(baseline_row)
        matrices["comparison"].append(comparison_row)
        matrices["differential"].append(diff_row)

    # Create subplots
    fig = make_subplots(
        rows=1,
        cols=3,
        subplot_titles=[
            f"<b>{baseline_population}</b>",
            f"<b>{comparison_population}</b>",
            "<b>Differential</b>",
        ],
        horizontal_spacing=0.08,
    )

    # Baseline heatmap
    fig.add_trace(
        go.Heatmap(
            z=matrices["baseline"],
            x=[f"T{p}" for p in time_periods],
            y=[str(c) for c in cohorts],
            colorscale="RdYlGn",
            showscale=False,
            hovertemplate="<b>Retention:</b> %{z:.1f}%<extra></extra>",
        ),
        row=1,
        col=1,
    )

    # Comparison heatmap
    fig.add_trace(
        go.Heatmap(
            z=matrices["comparison"],
            x=[f"T{p}" for p in time_periods],
            y=[str(c) for c in cohorts],
            colorscale="RdYlGn",
            showscale=False,
            hovertemplate="<b>Retention:</b> %{z:.1f}%<extra></extra>",
        ),
        row=1,
        col=2,
    )

    # Differential heatmap
    fig.add_trace(
        go.Heatmap(
            z=matrices["differential"],
            x=[f"T{p}" for p in time_periods],
            y=[str(c) for c in cohorts],
            colorscale="RdYlGn",
            zmid=0,
            colorbar=dict(title="Retention<br>Diff (pp)", x=1.02),
            hovertemplate="<b>Difference:</b> %{z:+.1f} pp<extra></extra>",
        ),
        row=1,
        col=3,
    )

    # Update layout
    if title is None:
        title = f"<b>Multi-Population Cohort Analysis:</b> {comparison_population} vs {baseline_population}"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        template="plotly_white",
    )

    # Update axes
    for i in range(1, 4):
        fig.update_xaxes(
            title_text=time_col if i == 2 else "", row=1, col=i, tickangle=-45
        )
        fig.update_yaxes(title_text=cohort_col if i == 1 else "", row=1, col=i)

    return fig
