import numpy as np
import pandas as pd
import plotly.graph_objects as go
from ipywidgets import Output, clear_output, display, widgets


def plot_percentile_risk_curve(
    df,
    feature,
    population_col="population",
    churn_col="is_churn",
    percentile_steps=10,
    outlier_percentile=(1, 99),
    populations=None,
    show_confidence=True,
    confidence_level=0.95,
    title=None,
    figsize=(1200, 600),
):
    """
    Creates a percentile risk curve showing:
    - X-axis: Percentile of the feature (0-100)
    - Y-axis: Churn rate at or below that percentile
    - Lines: One per population
    - Optional: Confidence bands

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe
    feature : str
        Name of continuous feature to analyze
    population_col : str
        Column name for population segments
    churn_col : str
        Column name for churn indicator (binary)
    percentile_steps : int
        Step size for percentile calculations (e.g., 10 = P0, P10, P20, ...)
    outlier_percentile : tuple
        (lower, upper) percentiles to clip outliers
    populations : list
        List of population values to analyze. If None, uses all unique values
    show_confidence : bool
        Whether to show confidence bands
    confidence_level : float
        Confidence level for bands (e.g., 0.95 = 95%)
    title : str
        Custom title. If None, auto-generated
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
    from scipy import stats

    # Defensive copy
    df = df.copy()

    # Filter valid data
    valid_mask = (
        df[feature].notna() & df[churn_col].notna() & df[population_col].notna()
    )
    df_valid = df[valid_mask]

    if len(df_valid) == 0:
        raise ValueError(f"No valid data for feature '{feature}'")

    # Determine populations
    if populations is None:
        populations = sorted(df_valid[population_col].unique())

    # Clip outliers for better visualization
    lower_bound = df_valid[feature].quantile(outlier_percentile[0] / 100)
    upper_bound = df_valid[feature].quantile(outlier_percentile[1] / 100)
    df_valid = df_valid[
        (df_valid[feature] >= lower_bound) & (df_valid[feature] <= upper_bound)
    ]

    # Create figure
    fig = go.Figure()

    # Define percentile points
    percentiles = list(range(0, 101, percentile_steps))

    # Color scheme
    colors = {
        "Shared": "#3498db",  # Blue
        "Train_Only": "#e74c3c",  # Red
        "Val_Only": "#2ecc71",  # Green
    }

    # Process each population
    for pop in populations:
        df_pop = df_valid[df_valid[population_col] == pop]

        percentile_values = []
        churn_rates = []
        lower_bounds = []
        upper_bounds = []
        sample_sizes = []

        for p in percentiles:
            # Get feature value at this percentile
            feature_value = df_pop[feature].quantile(p / 100)

            # Get all observations at or below this percentile
            df_below = df_pop[df_pop[feature] <= feature_value]

            if len(df_below) > 0:
                churn_rate = df_below[churn_col].mean() * 100  # Convert to percentage
                n = len(df_below)

                # Calculate confidence interval (Wilson score interval for proportions)
                if show_confidence and n > 10:
                    p_hat = df_below[churn_col].mean()
                    z = stats.norm.ppf((1 + confidence_level) / 2)

                    denominator = 1 + z**2 / n
                    center = (p_hat + z**2 / (2 * n)) / denominator
                    margin = (
                        z
                        * np.sqrt((p_hat * (1 - p_hat) + z**2 / (4 * n)) / n)
                        / denominator
                    )

                    lower_ci = max(0, (center - margin) * 100)
                    upper_ci = min(100, (center + margin) * 100)
                else:
                    lower_ci = churn_rate
                    upper_ci = churn_rate

                percentile_values.append(p)
                churn_rates.append(churn_rate)
                lower_bounds.append(lower_ci)
                upper_bounds.append(upper_ci)
                sample_sizes.append(n)

        # Add confidence band (if enabled)
        if show_confidence:
            fig.add_trace(
                go.Scatter(
                    x=percentile_values + percentile_values[::-1],
                    y=upper_bounds + lower_bounds[::-1],
                    fill="toself",
                    fillcolor=colors.get(pop, "gray"),
                    opacity=0.15,
                    line=dict(width=0),
                    showlegend=False,
                    hoverinfo="skip",
                    name=f"{pop} CI",
                )
            )

        # Add main line
        fig.add_trace(
            go.Scatter(
                x=percentile_values,
                y=churn_rates,
                name=f"{pop}",
                mode="lines+markers",
                line=dict(color=colors.get(pop, "gray"), width=3),
                marker=dict(size=6, line=dict(width=1, color="white")),
                hovertemplate=(
                    f"<b>{pop}</b><br>"
                    + "<b>Percentile:</b> P%{x}<br>"
                    + "<b>Cumulative Churn Rate:</b> %{y:.2f}%<br>"
                    + "<b>Sample Size:</b> %{customdata:,}<br>"
                    + "<extra></extra>"
                ),
                customdata=sample_sizes,
            )
        )

    # Configure layout
    if title is None:
        title = f'<b>Percentile Risk Curve:</b> {feature.replace("_", " ").title()}'

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        xaxis=dict(
            title="<b>Percentile (%)</b>",
            tickmode="linear",
            tick0=0,
            dtick=10,
            range=[0, 100],
            showgrid=True,
            gridwidth=1,
            gridcolor="lightgray",
        ),
        yaxis=dict(
            title="<b>Cumulative Churn Rate (%)</b>",
            showgrid=True,
            gridwidth=1,
            gridcolor="lightgray",
            rangemode="tozero",
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        hovermode="x unified",
        template="plotly_white",
    )

    return fig


# ============================================================================
# INTERACTIVE WIDGET WRAPPER FOR PERCENTILE RISK CURVE
# ============================================================================


def create_interactive_percentile_curve(df, continuous_features=None):
    """
    Creates an interactive widget-based explorer for percentile risk curves.

    Parameters:
    -----------
    df : pd.DataFrame
        Input dataframe with 'population' and 'is_churn' columns
    continuous_features : list
        List of continuous feature names to explore. If None, auto-detects.
    """

    # Auto-detect continuous features if not provided
    if continuous_features is None:
        continuous_features = df.select_dtypes(include=[np.number]).columns.tolist()
        # Remove non-feature columns
        exclude_cols = ["is_churn", "msno"]
        continuous_features = [f for f in continuous_features if f not in exclude_cols]

    # Sort for better UX
    continuous_features = sorted(continuous_features)

    # Create output widget to control display
    output = widgets.Output()

    # Create widgets
    feature_dropdown = widgets.Dropdown(
        options=continuous_features,
        value=continuous_features[0] if continuous_features else None,
        description="Feature:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    percentile_step = widgets.IntSlider(
        value=10,
        min=5,
        max=20,
        step=5,
        description="Percentile Step:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    outlier_lower = widgets.IntSlider(
        value=1,
        min=0,
        max=10,
        step=1,
        description="Lower %ile:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    outlier_upper = widgets.IntSlider(
        value=99,
        min=90,
        max=100,
        step=1,
        description="Upper %ile:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    show_confidence = widgets.Checkbox(
        value=True,
        description="Show Confidence Bands",
        style={"description_width": "initial"},
        layout=widgets.Layout(width="300px"),
    )

    confidence_level = widgets.FloatSlider(
        value=0.95,
        min=0.80,
        max=0.99,
        step=0.01,
        description="Confidence Level:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
        readout_format=".0%",
    )

    # Population checkboxes
    pop_shared = widgets.Checkbox(
        value=True,
        description="Shared (1.26% churn)",
        style={"description_width": "initial"},
        layout=widgets.Layout(width="300px"),
    )

    pop_train = widgets.Checkbox(
        value=True,
        description="Train_Only (42.42% churn)",
        style={"description_width": "initial"},
        layout=widgets.Layout(width="300px"),
    )

    pop_val = widgets.Checkbox(
        value=True,
        description="Val_Only (23.22% churn)",
        style={"description_width": "initial"},
        layout=widgets.Layout(width="300px"),
    )

    # Show/Hide toggle
    show_plot = widgets.ToggleButton(
        value=True,
        description="Show Plot",
        button_style="success",
        tooltip="Toggle plot visibility",
        icon="eye",
        layout=widgets.Layout(width="150px"),
    )

    # Update button
    update_button = widgets.Button(
        description="Update Plot",
        button_style="primary",
        tooltip="Click to refresh plot",
        icon="refresh",
        layout=widgets.Layout(width="150px"),
    )

    # Function to update plot
    def update_plot(button=None):
        with output:
            clear_output(wait=True)

            if not show_plot.value:
                print("📈 Curve hidden. Click 'Show Plot' to display.")
                return

            # Collect selected populations
            selected_pops = []
            if pop_shared.value:
                selected_pops.append("Shared")
            if pop_train.value:
                selected_pops.append("Train_Only")
            if pop_val.value:
                selected_pops.append("Val_Only")

            if not selected_pops:
                print("⚠️ Please select at least one population.")
                return

            try:
                fig = plot_percentile_risk_curve(
                    df=df,
                    feature=feature_dropdown.value,
                    percentile_steps=percentile_step.value,
                    outlier_percentile=(outlier_lower.value, outlier_upper.value),
                    populations=selected_pops,
                    show_confidence=show_confidence.value,
                    confidence_level=confidence_level.value,
                )
                fig.show()
            except Exception as e:
                print(f"❌ Error: {str(e)}")

    # Function to toggle plot visibility
    def toggle_visibility(change):
        if change["new"]:
            show_plot.description = "Hide Plot"
            show_plot.button_style = "success"
            show_plot.icon = "eye"
        else:
            show_plot.description = "Show Plot"
            show_plot.button_style = "warning"
            show_plot.icon = "eye-slash"
        update_plot()

    # Connect events
    update_button.on_click(update_plot)
    show_plot.observe(toggle_visibility, names="value")

    # Layout
    controls_box = widgets.VBox(
        [
            widgets.HTML("<h3>📈 Percentile Risk Curve Explorer</h3>"),
            widgets.HTML("<hr>"),
            widgets.HTML("<b>Feature Selection:</b>"),
            feature_dropdown,
            widgets.HTML("<br><b>Percentile & Outlier Control:</b>"),
            percentile_step,
            widgets.HBox([outlier_lower, outlier_upper]),
            widgets.HTML("<br><b>Confidence Settings:</b>"),
            show_confidence,
            confidence_level,
            widgets.HTML("<br><b>Population Segments:</b>"),
            widgets.HBox([pop_shared, pop_train, pop_val]),
            widgets.HTML("<br><b>Actions:</b>"),
            widgets.HBox([update_button, show_plot]),
            widgets.HTML("<hr>"),
            widgets.HTML(
                "<small><i>Curve shows cumulative churn rate up to each percentile</i></small>"
            ),
        ],
        layout=widgets.Layout(padding="10px", border="2px solid #ddd"),
    )

    # Display
    display(controls_box)
    display(output)

    # Initial plot
    with output:
        update_plot()
