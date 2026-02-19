"""Sankey diagram visualization utilities for flow analysis.

This module provides Sankey diagrams to visualize user flows, transitions,
and churn patterns across different dimensions.
"""

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go


def plot_churn_transition_sankey(
    df: pd.DataFrame,
    time1_col: str,
    time2_col: str,
    status_col: str = "is_churn",
    min_flow_threshold: int = 100,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1000, 600),
) -> go.Figure:
    """
    Creates a state transition Sankey showing how users move between churn states.

    Shows: Status (Time 1) → Status (Time 2) for the same users.
    Best for analyzing Shared population with data at multiple time points.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe with users at two time points
    time1_col : str
        Column name for status at time 1 (e.g., 'is_churn_jan')
    time2_col : str
        Column name for status at time 2 (e.g., 'is_churn_feb')
    status_col : str
        Base name for status (used in labels)
    min_flow_threshold : int
        Minimum users in a flow to display (filters small flows)
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Validate columns
    if time1_col not in df.columns or time2_col not in df.columns:
        raise ValueError(
            f"Required columns not found.\n"
            f"Need: {time1_col}, {time2_col}\n"
            f"Have: {list(df.columns)}"
        )

    # Remove rows with missing values
    df = df[[time1_col, time2_col]].dropna()

    # Map binary values to labels
    state_map = {0: "Active", 1: "Churned"}

    # Create transition counts
    transitions = df.groupby([time1_col, time2_col]).size().reset_index(name="count")

    # Filter small flows
    transitions = transitions[transitions["count"] >= min_flow_threshold]

    if len(transitions) == 0:
        raise ValueError(
            f"No transitions found with >= {min_flow_threshold} users. "
            f"Try lowering min_flow_threshold."
        )

    # Define nodes
    nodes = [
        "Active (T1)",
        "Churned (T1)",
        "Active (T2)",
        "Churned (T2)",
    ]

    node_colors = ["#2ecc71", "#e74c3c", "#2ecc71", "#e74c3c"]

    # Create node index mapping
    node_indices = {
        (0, "T1"): 0,  # Active at T1
        (1, "T1"): 1,  # Churned at T1
        (0, "T2"): 2,  # Active at T2
        (1, "T2"): 3,  # Churned at T2
    }

    # Build links
    source = []
    target = []
    value = []
    link_colors = []
    link_labels = []

    for _, row in transitions.iterrows():
        status_t1 = int(row[time1_col])
        status_t2 = int(row[time2_col])
        count = row["count"]

        source_idx = node_indices[(status_t1, "T1")]
        target_idx = node_indices[(status_t2, "T2")]

        source.append(source_idx)
        target.append(target_idx)
        value.append(count)

        # Color based on transition type
        if status_t1 == 0 and status_t2 == 0:
            # Active → Active (Retained)
            color = "rgba(46, 204, 113, 0.4)"
            label = "Retained"
        elif status_t1 == 0 and status_t2 == 1:
            # Active → Churned (New Churn)
            color = "rgba(231, 76, 60, 0.4)"
            label = "New Churn"
        elif status_t1 == 1 and status_t2 == 0:
            # Churned → Active (Reactivated)
            color = "rgba(52, 152, 219, 0.4)"
            label = "Reactivated"
        else:
            # Churned → Churned (Still Churned)
            color = "rgba(189, 195, 199, 0.4)"
            label = "Still Churned"

        link_colors.append(color)
        link_labels.append(f"{label}: {count:,}")

    # Create Sankey diagram
    fig = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=15,
                    thickness=20,
                    line=dict(color="white", width=2),
                    label=nodes,
                    color=node_colors,
                ),
                link=dict(
                    source=source,
                    target=target,
                    value=value,
                    color=link_colors,
                    label=link_labels,
                ),
            )
        ]
    )

    # Update layout
    if title is None:
        title = "<b>Churn State Transitions</b>"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        font=dict(size=12),
    )

    return fig


def plot_population_churn_sankey(
    df: pd.DataFrame,
    population_col: str = "population",
    churn_col: str = "is_churn",
    min_flow_threshold: int = 1000,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1000, 600),
) -> go.Figure:
    """
    Creates a Sankey showing flow from population segments to churn outcomes.

    Highly insightful for understanding which populations have higher churn rates.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    population_col : str
        Column name for population segments
    churn_col : str
        Column name for churn indicator (0 = retained, 1 = churned)
    min_flow_threshold : int
        Minimum users in a flow to display
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Validate columns
    required_cols = [population_col, churn_col]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Missing required columns: {missing_cols}\n"
            f"Available columns: {list(df.columns)}"
        )

    # Remove rows with missing values
    df = df[[population_col, churn_col]].dropna()

    # Create flow counts
    flows = df.groupby([population_col, churn_col]).size().reset_index(name="count")

    # Filter small flows
    flows = flows[flows["count"] >= min_flow_threshold]

    if len(flows) == 0:
        raise ValueError(
            f"No flows found with >= {min_flow_threshold} users. "
            f"Try lowering min_flow_threshold."
        )

    # Get unique populations and outcomes
    populations = sorted(df[population_col].unique())
    outcomes = ["Retained", "Churned"]

    # Define nodes
    nodes = populations + outcomes
    n_pops = len(populations)

    # Node colors
    pop_colors = ["#3498db", "#e74c3c", "#2ecc71"]  # Blue, Red, Green
    outcome_colors = ["#2ecc71", "#e74c3c"]  # Green for retained, Red for churned

    node_colors = pop_colors[:n_pops] + outcome_colors

    # Create node index mapping
    node_indices = {pop: i for i, pop in enumerate(populations)}
    node_indices["Retained"] = n_pops
    node_indices["Churned"] = n_pops + 1

    # Build links
    source = []
    target = []
    value = []
    link_colors = []
    link_labels = []

    for _, row in flows.iterrows():
        pop = row[population_col]
        churn_status = int(row[churn_col])
        count = row["count"]

        source_idx = node_indices[pop]
        target_idx = node_indices["Churned" if churn_status == 1 else "Retained"]

        source.append(source_idx)
        target.append(target_idx)
        value.append(count)

        # Link color based on outcome
        if churn_status == 1:
            color = "rgba(231, 76, 60, 0.3)"  # Red for churn
        else:
            color = "rgba(46, 204, 113, 0.3)"  # Green for retention

        link_colors.append(color)

        # Calculate churn rate for this flow
        pop_total = df[df[population_col] == pop].shape[0]
        rate = (count / pop_total) * 100 if pop_total > 0 else 0
        link_labels.append(f"{count:,} ({rate:.1f}%)")

    # Create Sankey diagram
    fig = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=15,
                    thickness=20,
                    line=dict(color="white", width=2),
                    label=nodes,
                    color=node_colors,
                ),
                link=dict(
                    source=source,
                    target=target,
                    value=value,
                    color=link_colors,
                    label=link_labels,
                ),
            )
        ]
    )

    # Update layout
    if title is None:
        title = "<b>Population → Churn Outcome Flow</b>"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        font=dict(size=12),
    )

    return fig


def plot_demographic_funnel_sankey(
    df: pd.DataFrame,
    feature_cols: List[str],
    churn_col: str = "is_churn",
    min_flow_threshold: int = 500,
    max_categories_per_feature: int = 5,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1400, 700),
) -> go.Figure:
    """
    Creates a multi-feature funnel Sankey showing user flow through demographics.

    Reveals hidden patterns: Feature 1 → Feature 2 → ... → Churn Status

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    feature_cols : list
        List of feature columns to show in sequence (e.g., ['age_group', 'gender', 'city'])
    churn_col : str
        Column name for churn indicator
    min_flow_threshold : int
        Minimum users in a flow to display
    max_categories_per_feature : int
        Maximum categories to show per feature (top N by count)
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Validate columns
    required_cols = feature_cols + [churn_col]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Missing required columns: {missing_cols}\n"
            f"Available columns: {list(df.columns)}"
        )

    # Remove rows with missing values
    df = df[required_cols].dropna()

    # Limit categories per feature to top N
    for col in feature_cols:
        top_categories = (
            df[col].value_counts().nlargest(max_categories_per_feature).index
        )
        df = df[df[col].isin(top_categories)]

    # Build nodes dynamically
    nodes = []
    node_colors = []
    node_indices = {}
    current_idx = 0

    # Color palettes for each stage
    color_palettes = [
        ["#3498db", "#2980b9", "#5dade2", "#85c1e9", "#aed6f1"],  # Blues
        ["#e74c3c", "#c0392b", "#ec7063", "#f1948a", "#f5b7b1"],  # Reds
        ["#2ecc71", "#27ae60", "#58d68d", "#82e0aa", "#abebc6"],  # Greens
        ["#f39c12", "#d68910", "#f8c471", "#fad7a0", "#fdebd0"],  # Oranges
    ]

    # Add nodes for each feature stage
    for stage_idx, col in enumerate(feature_cols):
        categories = sorted(df[col].unique())
        palette = color_palettes[stage_idx % len(color_palettes)]

        for cat_idx, cat in enumerate(categories):
            node_label = f"{col}: {cat}"
            nodes.append(node_label)
            node_colors.append(palette[cat_idx % len(palette)])
            node_indices[(col, cat)] = current_idx
            current_idx += 1

    # Add outcome nodes
    nodes.extend(["Retained", "Churned"])
    node_colors.extend(["#2ecc71", "#e74c3c"])
    node_indices[("outcome", 0)] = current_idx
    node_indices[("outcome", 1)] = current_idx + 1

    # Build links between stages
    source = []
    target = []
    value = []
    link_colors = []

    # Links between consecutive feature stages
    for i in range(len(feature_cols) - 1):
        col1 = feature_cols[i]
        col2 = feature_cols[i + 1]

        flows = df.groupby([col1, col2]).size().reset_index(name="count")
        flows = flows[flows["count"] >= min_flow_threshold]

        for _, row in flows.iterrows():
            source.append(node_indices[(col1, row[col1])])
            target.append(node_indices[(col2, row[col2])])
            value.append(row["count"])
            link_colors.append("rgba(100, 100, 100, 0.2)")

    # Links from last feature to outcome
    last_col = feature_cols[-1]
    outcome_flows = df.groupby([last_col, churn_col]).size().reset_index(name="count")
    outcome_flows = outcome_flows[outcome_flows["count"] >= min_flow_threshold]

    for _, row in outcome_flows.iterrows():
        source.append(node_indices[(last_col, row[last_col])])
        target.append(node_indices[("outcome", int(row[churn_col]))])
        value.append(row["count"])

        # Color based on outcome
        if row[churn_col] == 1:
            link_colors.append("rgba(231, 76, 60, 0.3)")
        else:
            link_colors.append("rgba(46, 204, 113, 0.3)")

    # Create Sankey diagram
    fig = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=15,
                    thickness=15,
                    line=dict(color="white", width=1),
                    label=nodes,
                    color=node_colors,
                ),
                link=dict(
                    source=source,
                    target=target,
                    value=value,
                    color=link_colors,
                ),
            )
        ]
    )

    # Update layout
    if title is None:
        feature_names = " → ".join(
            [col.replace("_", " ").title() for col in feature_cols]
        )
        title = f"<b>Demographic Funnel:</b> {feature_names} → Churn"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=16)),
        width=figsize[0],
        height=figsize[1],
        font=dict(size=10),
    )

    return fig


def plot_cohort_lifecycle_sankey(
    df: pd.DataFrame,
    cohort_col: str,
    tenure_col: str,
    churn_col: str = "is_churn",
    min_flow_threshold: int = 500,
    max_cohorts: int = 5,
    max_tenure_groups: int = 5,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1400, 700),
) -> go.Figure:
    """
    Creates a lifecycle Sankey showing cohort flow through tenure stages to churn.

    Shows: Registration Cohort → Tenure Group → Churn Status

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    cohort_col : str
        Column name for cohort (e.g., 'registration_year', 'registration_cohort')
    tenure_col : str
        Column name for tenure groups (e.g., 'tenure_group')
    churn_col : str
        Column name for churn indicator
    min_flow_threshold : int
        Minimum users in a flow to display
    max_cohorts : int
        Maximum cohorts to show (top N by size)
    max_tenure_groups : int
        Maximum tenure groups to show (top N by size)
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Validate columns
    required_cols = [cohort_col, tenure_col, churn_col]
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Missing required columns: {missing_cols}\n"
            f"Available columns: {list(df.columns)}"
        )

    # Remove rows with missing values
    df = df[required_cols].dropna()

    # Limit to top cohorts and tenure groups
    top_cohorts = df[cohort_col].value_counts().nlargest(max_cohorts).index
    df = df[df[cohort_col].isin(top_cohorts)]

    top_tenure = df[tenure_col].value_counts().nlargest(max_tenure_groups).index
    df = df[df[tenure_col].isin(top_tenure)]

    # Build nodes
    nodes = []
    node_colors = []
    node_indices = {}
    current_idx = 0

    # Cohort nodes (blues)
    cohorts = sorted(top_cohorts)
    cohort_colors = ["#3498db", "#2980b9", "#5dade2", "#85c1e9", "#aed6f1"]
    for i, cohort in enumerate(cohorts):
        node_label = f"Cohort: {cohort}"
        nodes.append(node_label)
        node_colors.append(cohort_colors[i % len(cohort_colors)])
        node_indices[("cohort", cohort)] = current_idx
        current_idx += 1

    # Tenure nodes (oranges)
    tenures = sorted(top_tenure, key=lambda x: str(x))
    tenure_colors = ["#f39c12", "#d68910", "#f8c471", "#fad7a0", "#fdebd0"]
    for i, tenure in enumerate(tenures):
        node_label = f"Tenure: {tenure}"
        nodes.append(node_label)
        node_colors.append(tenure_colors[i % len(tenure_colors)])
        node_indices[("tenure", tenure)] = current_idx
        current_idx += 1

    # Outcome nodes
    nodes.extend(["Retained", "Churned"])
    node_colors.extend(["#2ecc71", "#e74c3c"])
    node_indices[("outcome", 0)] = current_idx
    node_indices[("outcome", 1)] = current_idx + 1

    # Build links
    source = []
    target = []
    value = []
    link_colors = []

    # Cohort → Tenure
    cohort_tenure_flows = (
        df.groupby([cohort_col, tenure_col]).size().reset_index(name="count")
    )
    cohort_tenure_flows = cohort_tenure_flows[
        cohort_tenure_flows["count"] >= min_flow_threshold
    ]

    for _, row in cohort_tenure_flows.iterrows():
        source.append(node_indices[("cohort", row[cohort_col])])
        target.append(node_indices[("tenure", row[tenure_col])])
        value.append(row["count"])
        link_colors.append("rgba(100, 100, 100, 0.2)")

    # Tenure → Outcome
    tenure_outcome_flows = (
        df.groupby([tenure_col, churn_col]).size().reset_index(name="count")
    )
    tenure_outcome_flows = tenure_outcome_flows[
        tenure_outcome_flows["count"] >= min_flow_threshold
    ]

    for _, row in tenure_outcome_flows.iterrows():
        source.append(node_indices[("tenure", row[tenure_col])])
        target.append(node_indices[("outcome", int(row[churn_col]))])
        value.append(row["count"])

        # Color based on outcome
        if row[churn_col] == 1:
            link_colors.append("rgba(231, 76, 60, 0.3)")
        else:
            link_colors.append("rgba(46, 204, 113, 0.3)")

    # Create Sankey diagram
    fig = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=15,
                    thickness=20,
                    line=dict(color="white", width=2),
                    label=nodes,
                    color=node_colors,
                ),
                link=dict(
                    source=source,
                    target=target,
                    value=value,
                    color=link_colors,
                ),
            )
        ]
    )

    # Update layout
    if title is None:
        title = "<b>Cohort Lifecycle Flow:</b> Cohort → Tenure → Churn"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        font=dict(size=12),
    )

    return fig
