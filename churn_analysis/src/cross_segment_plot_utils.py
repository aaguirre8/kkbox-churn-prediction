"""Advanced visualization utilities for churn analysis.

This module provides high-impact, multi-population visualizations for
cross-segmentation analysis and risk identification.
"""

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plot_multi_population_heatmaps(
    df: pd.DataFrame,
    cat1: str,
    cat2: str,
    population_col: str = "population",
    churn_col: str = "is_churn",
    populations: Optional[List[str]] = None,
    metric: str = "churn_rate",
    min_sample_size: int = 30,
    colorscale: str = "Blues",
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1400, 500),
) -> go.Figure:
    """
    Creates side-by-side heatmaps showing cross-segmentation for each population.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    cat1 : str
        First categorical variable (rows)
    cat2 : str
        Second categorical variable (columns)
    population_col : str
        Column name for population segments
    churn_col : str
        Column name for churn indicator (binary)
    populations : list, optional
        List of populations to show. If None, uses all unique values
    metric : str
        Metric to display: 'churn_rate', 'count', or 'churn_count'
    min_sample_size : int
        Minimum samples to consider stable
    colorscale : str
        Plotly colorscale name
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

    # Create subplots
    fig = make_subplots(
        rows=1,
        cols=n_pops,
        subplot_titles=[f"<b>{pop}</b>" for pop in populations],
        horizontal_spacing=0.12,
        shared_yaxes=True,
    )

    # Get unique categories (sorted)
    cat1_vals = sorted(df[cat1].dropna().unique())
    cat2_vals = sorted(df[cat2].dropna().unique())

    # Determine shared colorscale range for consistent comparison
    all_values = []

    for pop in populations:
        df_pop = df[df[population_col] == pop]

        for c1 in cat1_vals:
            for c2 in cat2_vals:
                mask = (df_pop[cat1] == c1) & (df_pop[cat2] == c2)
                df_seg = df_pop[mask]

                if len(df_seg) > 0:
                    if metric == "churn_rate":
                        value = df_seg[churn_col].mean() * 100
                    elif metric == "count":
                        value = len(df_seg)
                    elif metric == "churn_count":
                        value = df_seg[churn_col].sum()
                    else:
                        value = 0
                    all_values.append(value)

    # Set shared color range
    if all_values:
        zmin, zmax = 0, max(all_values) if metric == "churn_rate" else None
    else:
        zmin, zmax = 0, None

    # Create heatmap for each population
    for idx, pop in enumerate(populations):
        df_pop = df[df[population_col] == pop]

        # Build matrix
        matrix = []
        annotations = []

        for c1 in cat1_vals:
            row = []
            row_annotations = []

            for c2 in cat2_vals:
                mask = (df_pop[cat1] == c1) & (df_pop[cat2] == c2)
                df_seg = df_pop[mask]

                if len(df_seg) > 0:
                    count = len(df_seg)
                    churn_rate = df_seg[churn_col].mean() * 100

                    if metric == "churn_rate":
                        value = churn_rate
                        text = f"{churn_rate:.1f}%<br>n={count:,}"
                    elif metric == "count":
                        value = count
                        text = f"{count:,}"
                    elif metric == "churn_count":
                        value = df_seg[churn_col].sum()
                        text = f"{int(value):,}<br>({churn_rate:.1f}%)"

                    if count < min_sample_size:
                        text += "<br>⚠️"

                    row.append(value)
                    row_annotations.append(text)
                else:
                    row.append(np.nan)
                    row_annotations.append("No data")

            matrix.append(row)
            annotations.append(row_annotations)

        # Add heatmap
        showscale = idx == n_pops - 1  # Only show colorbar on last subplot

        fig.add_trace(
            go.Heatmap(
                z=matrix,
                x=cat2_vals,
                y=cat1_vals,
                text=annotations,
                texttemplate="%{text}",
                textfont={"size": 10, "color": "white"},
                colorscale=colorscale,
                colorbar=(
                    dict(
                        title=dict(
                            text=(
                                "Churn Rate (%)" if metric == "churn_rate" else "Count"
                            ),
                            side="right",
                        ),
                        x=1.02 if showscale else 1.0,
                    )
                    if showscale
                    else None
                ),
                showscale=showscale,
                zmin=zmin,
                zmax=zmax,
                hovertemplate=(
                    f"<b>{cat1}:</b> %{{y}}<br>"
                    + f"<b>{cat2}:</b> %{{x}}<br>"
                    + f"<b>Value:</b> %{{z:.2f}}<br>"
                    + "<extra></extra>"
                ),
            ),
            row=1,
            col=idx + 1,
        )

    # Update layout
    if title is None:
        metric_name = "Churn Rate" if metric == "churn_rate" else "User Count"
        title = f"<b>{metric_name}:</b> {cat1} × {cat2} by Population"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        template="plotly_white",
        font=dict(size=11),
    )

    # Update axes
    for i in range(1, n_pops + 1):
        fig.update_xaxes(title_text=cat2 if i == 2 else "", row=1, col=i, tickangle=-45)
        fig.update_yaxes(title_text=cat1 if i == 1 else "", row=1, col=i)

    return fig


def plot_population_bubble_matrix(
    df: pd.DataFrame,
    cat1: str,
    cat2: str,
    population_col: str = "population",
    churn_col: str = "is_churn",
    populations: Optional[List[str]] = None,
    min_sample_size: int = 30,
    bubble_scale: float = 0.3,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1200, 700),
) -> go.Figure:
    """
    Creates a bubble matrix showing 4 dimensions:
    - X-axis: Category 1
    - Y-axis: Category 2
    - Bubble size: User count
    - Bubble color: Churn rate
    - Multiple bubbles per cell (one per population)

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    cat1 : str
        First categorical variable (x-axis)
    cat2 : str
        Second categorical variable (y-axis)
    population_col : str
        Column name for population segments
    churn_col : str
        Column name for churn indicator
    populations : list, optional
        List of populations to show
    min_sample_size : int
        Minimum samples to show bubble
    bubble_scale : float
        Scaling factor for bubble sizes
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

    # Get unique categories
    cat1_vals = sorted(df[cat1].dropna().unique())
    cat2_vals = sorted(df[cat2].dropna().unique())

    # Population colors
    colors = {
        "Shared": "#3498db",  # Blue
        "Train_Only": "#e74c3c",  # Red
        "Val_Only": "#2ecc71",  # Green
    }

    # Offset positions for overlapping bubbles
    offsets = {0: -0.15, 1: 0.0, 2: 0.15}  # Left  # Center  # Right

    fig = go.Figure()

    # Create bubbles for each population
    for pop_idx, pop in enumerate(populations):
        df_pop = df[df[population_col] == pop]

        x_positions = []
        y_positions = []
        sizes = []
        churn_rates = []
        hover_texts = []

        for i, c1_val in enumerate(cat1_vals):
            for j, c2_val in enumerate(cat2_vals):
                mask = (df_pop[cat1] == c1_val) & (df_pop[cat2] == c2_val)
                df_seg = df_pop[mask]

                if len(df_seg) >= min_sample_size:
                    count = len(df_seg)
                    churn_rate = df_seg[churn_col].mean() * 100

                    # Position with offset to avoid overlap
                    x_pos = i + offsets.get(pop_idx, 0)
                    y_pos = j

                    x_positions.append(x_pos)
                    y_positions.append(y_pos)
                    sizes.append(count)
                    churn_rates.append(churn_rate)

                    hover_text = (
                        f"<b>Population:</b> {pop}<br>"
                        f"<b>{cat1}:</b> {c1_val}<br>"
                        f"<b>{cat2}:</b> {c2_val}<br>"
                        f"<b>Users:</b> {count:,}<br>"
                        f"<b>Churn Rate:</b> {churn_rate:.2f}%"
                    )
                    hover_texts.append(hover_text)

        # Add scatter trace
        if x_positions:
            fig.add_trace(
                go.Scatter(
                    x=x_positions,
                    y=y_positions,
                    mode="markers",
                    name=pop,
                    marker=dict(
                        size=[s * bubble_scale for s in sizes],
                        color=churn_rates,
                        colorscale="RdYlGn_r",  # Red (high churn) to Green (low churn)
                        showscale=(pop_idx == len(populations) - 1),
                        colorbar=dict(title="Churn Rate (%)", x=1.02),
                        line=dict(width=2, color=colors.get(pop, "gray")),
                        cmin=0,
                        cmax=100,
                        opacity=0.8,
                    ),
                    text=hover_texts,
                    hovertemplate="%{text}<extra></extra>",
                    showlegend=True,
                )
            )

    # Update layout
    if title is None:
        title = f"<b>Population Bubble Matrix:</b> {cat1} × {cat2}"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        xaxis=dict(
            title=f"<b>{cat1}</b>",
            tickmode="array",
            tickvals=list(range(len(cat1_vals))),
            ticktext=cat1_vals,
            showgrid=True,
            gridcolor="lightgray",
        ),
        yaxis=dict(
            title=f"<b>{cat2}</b>",
            tickmode="array",
            tickvals=list(range(len(cat2_vals))),
            ticktext=cat2_vals,
            showgrid=True,
            gridcolor="lightgray",
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            title="Population",
        ),
        template="plotly_white",
        hovermode="closest",
    )

    return fig


def plot_risk_differential_heatmap(
    df: pd.DataFrame,
    cat1: str,
    cat2: str,
    population_col: str = "population",
    churn_col: str = "is_churn",
    baseline_population: str = "Shared",
    comparison_population: str = "Train_Only",
    min_sample_size: int = 30,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (900, 600),
) -> go.Figure:
    """
    Creates a heatmap showing the DIFFERENCE in churn rates between two populations.
    Highlights segments where one population is significantly more at risk.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    cat1 : str
        First categorical variable (rows)
    cat2 : str
        Second categorical variable (columns)
    population_col : str
        Column name for population segments
    churn_col : str
        Column name for churn indicator
    baseline_population : str
        Reference population (e.g., 'Shared')
    comparison_population : str
        Population to compare (e.g., 'Train_Only')
    min_sample_size : int
        Minimum samples in BOTH populations to show difference
    title : str, optional
        Custom title
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    df = df.copy()

    # Get unique categories
    cat1_vals = sorted(df[cat1].dropna().unique())
    cat2_vals = sorted(df[cat2].dropna().unique())

    # Separate dataframes
    df_baseline = df[df[population_col] == baseline_population]
    df_comparison = df[df[population_col] == comparison_population]

    # Build differential matrix
    diff_matrix = []
    annotations = []

    for c1 in cat1_vals:
        row = []
        row_annotations = []

        for c2 in cat2_vals:
            # Baseline segment
            mask_base = (df_baseline[cat1] == c1) & (df_baseline[cat2] == c2)
            df_seg_base = df_baseline[mask_base]

            # Comparison segment
            mask_comp = (df_comparison[cat1] == c1) & (df_comparison[cat2] == c2)
            df_seg_comp = df_comparison[mask_comp]

            if (
                len(df_seg_base) >= min_sample_size
                and len(df_seg_comp) >= min_sample_size
            ):
                churn_base = df_seg_base[churn_col].mean() * 100
                churn_comp = df_seg_comp[churn_col].mean() * 100

                diff = churn_comp - churn_base

                row.append(diff)

                # Annotation
                annotation = (
                    f"{diff:+.1f}pp<br>"
                    f"{baseline_population[:3]}: {churn_base:.1f}%<br>"
                    f"{comparison_population[:3]}: {churn_comp:.1f}%<br>"
                    f"n={len(df_seg_base):,}/{len(df_seg_comp):,}"
                )
                row_annotations.append(annotation)
            else:
                row.append(np.nan)
                row_annotations.append("Low sample")

        diff_matrix.append(row)
        annotations.append(row_annotations)

    # Create heatmap
    fig = go.Figure()

    fig.add_trace(
        go.Heatmap(
            z=diff_matrix,
            x=cat2_vals,
            y=cat1_vals,
            text=annotations,
            texttemplate="%{text}",
            textfont={"size": 10, "color": "white"},
            colorscale="RdYlGn_r",  # Red = worse, Green = better/similar
            zmid=0,  # Center at zero (no difference)
            colorbar=dict(
                title=dict(text="Churn Rate<br>Difference (pp)", side="right"),
                ticksuffix=" pp",
            ),
            hovertemplate=(
                f"<b>{cat1}:</b> %{{y}}<br>"
                + f"<b>{cat2}:</b> %{{x}}<br>"
                + "<b>Difference:</b> %{z:.2f} pp<br>"
                + "<extra></extra>"
            ),
        )
    )

    # Update layout
    if title is None:
        title = (
            f"<b>Risk Differential:</b> {comparison_population} vs {baseline_population}<br>"
            f"<sub>{cat1} × {cat2}</sub>"
        )

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        xaxis=dict(title=cat2, tickangle=-45),
        yaxis=dict(title=cat1),
        template="plotly_white",
        font=dict(size=11),
    )

    return fig


def plot_sankey_flow_diagram(
    df: pd.DataFrame,
    cat1: str,
    cat2: str,
    population_col: str = "population",
    churn_col: str = "is_churn",
    populations: Optional[List[str]] = None,
    min_flow_size: int = 100,
    title: Optional[str] = None,
    figsize: Tuple[int, int] = (1200, 800),
) -> go.Figure:
    """
    Creates a Sankey diagram showing user flow through:
    Population → Category 1 → Category 2 → Churn Outcome

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    cat1 : str
        First categorical variable
    cat2 : str
        Second categorical variable
    population_col : str
        Column name for population segments
    churn_col : str
        Column name for churn indicator
    populations : list, optional
        List of populations to show
    min_flow_size : int
        Minimum users to show a flow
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

    # Create node labels and indices
    nodes = []
    node_indices = {}
    current_idx = 0

    # Layer 1: Populations
    for pop in populations:
        nodes.append(f"{pop}")
        node_indices[f"pop_{pop}"] = current_idx
        current_idx += 1

    # Layer 2: Category 1 values
    cat1_vals = sorted(df[cat1].dropna().unique())
    for val in cat1_vals:
        nodes.append(f"{cat1}: {val}")
        node_indices[f"cat1_{val}"] = current_idx
        current_idx += 1

    # Layer 3: Category 2 values
    cat2_vals = sorted(df[cat2].dropna().unique())
    for val in cat2_vals:
        nodes.append(f"{cat2}: {val}")
        node_indices[f"cat2_{val}"] = current_idx
        current_idx += 1

    # Layer 4: Churn outcomes
    nodes.append("No Churn")
    node_indices["outcome_0"] = current_idx
    current_idx += 1

    nodes.append("Churn")
    node_indices["outcome_1"] = current_idx
    current_idx += 1

    # Build flows
    sources = []
    targets = []
    values = []
    colors = []

    # Population colors
    pop_colors = {
        "Shared": "rgba(52, 152, 219, 0.4)",  # Blue
        "Train_Only": "rgba(231, 76, 60, 0.4)",  # Red
        "Val_Only": "rgba(46, 204, 113, 0.4)",  # Green
    }

    # Flow 1: Population → Cat1
    for pop in populations:
        df_pop = df[df[population_col] == pop]

        for val in cat1_vals:
            df_flow = df_pop[df_pop[cat1] == val]
            count = len(df_flow)

            if count >= min_flow_size:
                sources.append(node_indices[f"pop_{pop}"])
                targets.append(node_indices[f"cat1_{val}"])
                values.append(count)
                colors.append(pop_colors.get(pop, "rgba(128, 128, 128, 0.4)"))

    # Flow 2: Cat1 → Cat2
    for val1 in cat1_vals:
        df_cat1 = df[df[cat1] == val1]

        for val2 in cat2_vals:
            df_flow = df_cat1[df_cat1[cat2] == val2]
            count = len(df_flow)

            if count >= min_flow_size:
                sources.append(node_indices[f"cat1_{val1}"])
                targets.append(node_indices[f"cat2_{val2}"])
                values.append(count)
                colors.append("rgba(150, 150, 150, 0.3)")

    # Flow 3: Cat2 → Churn outcome
    for val2 in cat2_vals:
        df_cat2 = df[df[cat2] == val2]

        for outcome in [0, 1]:
            df_flow = df_cat2[df_cat2[churn_col] == outcome]
            count = len(df_flow)

            if count >= min_flow_size:
                sources.append(node_indices[f"cat2_{val2}"])
                targets.append(node_indices[f"outcome_{outcome}"])
                values.append(count)

                # Color by outcome
                if outcome == 0:
                    colors.append("rgba(46, 204, 113, 0.5)")  # Green for no churn
                else:
                    colors.append("rgba(231, 76, 60, 0.5)")  # Red for churn

    # Create Sankey diagram
    fig = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=15,
                    thickness=20,
                    line=dict(color="white", width=2),
                    label=nodes,
                    color=[
                        # Population nodes
                        (
                            "#3498db"
                            if i < len(populations)
                            else
                            # Cat1 nodes
                            (
                                "#95a5a6"
                                if i < len(populations) + len(cat1_vals)
                                else
                                # Cat2 nodes
                                (
                                    "#7f8c8d"
                                    if i
                                    < len(populations) + len(cat1_vals) + len(cat2_vals)
                                    else
                                    # Outcome nodes
                                    "#2ecc71" if nodes[i] == "No Churn" else "#e74c3c"
                                )
                            )
                        )
                        for i in range(len(nodes))
                    ],
                ),
                link=dict(source=sources, target=targets, value=values, color=colors),
            )
        ]
    )

    # Update layout
    if title is None:
        title = f"<b>User Flow:</b> {population_col} → {cat1} → {cat2} → Churn"

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        font=dict(size=12),
        plot_bgcolor="white",
    )

    return fig


# ============================================================================
# INTERACTIVE WIDGET WRAPPERS (Optional - for Jupyter)
# ============================================================================


def create_cross_segment_explorer(
    df: pd.DataFrame,
    categorical_features: Optional[List[str]] = None,
    population_col: str = "population",
    churn_col: str = "is_churn",
):
    """
    Creates an interactive widget-based explorer for cross-segmentation analysis.
    Includes all 4 visualization types with controls.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    categorical_features : list, optional
        List of categorical feature names. If None, auto-detects.
    population_col : str
        Column name for population segments
    churn_col : str
        Column name for churn indicator
    """
    try:
        from IPython.display import clear_output, display
        from ipywidgets import fixed, interact, interactive, widgets
    except ImportError:
        print("⚠️ ipywidgets not installed. Install with: pip install ipywidgets")
        return

    # Auto-detect categorical features if not provided
    if categorical_features is None:
        categorical_features = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()
        # Remove system columns
        exclude_cols = [population_col, churn_col, "msno", "user_id"]
        categorical_features = [
            f for f in categorical_features if f not in exclude_cols
        ]

    categorical_features = sorted(categorical_features)

    if len(categorical_features) < 2:
        print("⚠️ Need at least 2 categorical features for cross-segmentation.")
        return

    # Create output widget
    output = widgets.Output()

    # Widgets
    viz_type = widgets.Dropdown(
        options=[
            "Multi-Population Heatmaps",
            "Population Bubble Matrix",
            "Risk Differential Heatmap",
            "Sankey Flow Diagram",
        ],
        value="Multi-Population Heatmaps",
        description="Visualization:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="450px"),
    )

    cat1_dropdown = widgets.Dropdown(
        options=categorical_features,
        value=categorical_features[0],
        description="Category 1:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    cat2_dropdown = widgets.Dropdown(
        options=categorical_features,
        value=(
            categorical_features[1]
            if len(categorical_features) > 1
            else categorical_features[0]
        ),
        description="Category 2:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    min_sample = widgets.IntSlider(
        value=50,
        min=10,
        max=200,
        step=10,
        description="Min Sample:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    update_button = widgets.Button(
        description="Update Plot",
        button_style="primary",
        icon="refresh",
        layout=widgets.Layout(width="150px"),
    )

    def update_plot(button=None):
        with output:
            clear_output(wait=True)

            try:
                if viz_type.value == "Multi-Population Heatmaps":
                    fig = plot_multi_population_heatmaps(
                        df=df,
                        cat1=cat1_dropdown.value,
                        cat2=cat2_dropdown.value,
                        population_col=population_col,
                        churn_col=churn_col,
                        min_sample_size=min_sample.value,
                    )
                elif viz_type.value == "Population Bubble Matrix":
                    fig = plot_population_bubble_matrix(
                        df=df,
                        cat1=cat1_dropdown.value,
                        cat2=cat2_dropdown.value,
                        population_col=population_col,
                        churn_col=churn_col,
                        min_sample_size=min_sample.value,
                    )
                elif viz_type.value == "Risk Differential Heatmap":
                    fig = plot_risk_differential_heatmap(
                        df=df,
                        cat1=cat1_dropdown.value,
                        cat2=cat2_dropdown.value,
                        population_col=population_col,
                        churn_col=churn_col,
                        min_sample_size=min_sample.value,
                    )
                elif viz_type.value == "Sankey Flow Diagram":
                    fig = plot_sankey_flow_diagram(
                        df=df,
                        cat1=cat1_dropdown.value,
                        cat2=cat2_dropdown.value,
                        population_col=population_col,
                        churn_col=churn_col,
                        min_flow_size=min_sample.value,
                    )

                fig.show()
            except Exception as e:
                print(f"❌ Error: {str(e)}")

    update_button.on_click(update_plot)

    # Layout
    controls = widgets.VBox(
        [
            widgets.HTML("<h3>🔍 Cross-Segmentation Explorer</h3>"),
            widgets.HTML("<hr>"),
            viz_type,
            widgets.HTML("<br><b>Select Categories:</b>"),
            cat1_dropdown,
            cat2_dropdown,
            widgets.HTML("<br><b>Settings:</b>"),
            min_sample,
            widgets.HTML("<br>"),
            update_button,
            widgets.HTML("<hr>"),
        ],
        layout=widgets.Layout(padding="10px", border="2px solid #ddd"),
    )

    display(controls)
    display(output)

    # Initial plot
    with output:
        update_plot()
