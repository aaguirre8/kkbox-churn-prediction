import numpy as np
import pandas as pd
import plotly.graph_objects as go
from ipywidgets import Output, clear_output, display, widgets
from plotly.subplots import make_subplots


def plot_metric_vs_churn_multi_population(
    df,
    feature,
    population_col="population",
    churn_col="is_churn",
    bins=20,
    outlier_percentile=(1, 99),
    min_bin_size=30,
    populations=None,
    title=None,
    figsize=(1200, 600),
):
    """
    Creates a multi-population overlay chart showing:
    - Histogram: Combined distribution of continuous variable
    - Lines: Churn rate per bin for each population (with dual y-axis)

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
    bins : int or array
        Number of bins or explicit bin edges
    outlier_percentile : tuple
        (lower, upper) percentiles to clip outliers for visualization
    min_bin_size : int
        Minimum samples per bin to mark as stable
    populations : list
        List of population values to analyze. If None, uses all unique values
    title : str
        Custom title. If None, auto-generated
    figsize : tuple
        (width, height) in pixels

    Returns:
    --------
    plotly.graph_objects.Figure
    """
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

    # Create bins
    df_valid["bin"] = pd.cut(df_valid[feature], bins=bins, duplicates="drop")

    # Calculate bin centers for plotting
    df_valid["bin_center"] = df_valid["bin"].apply(
        lambda x: x.mid if pd.notna(x) else np.nan
    )

    # Create figure with secondary y-axis
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # 1. Add histogram (all populations combined)
    hist_data = df_valid.groupby("bin", observed=True).size().reset_index(name="count")
    hist_data["bin_center"] = hist_data["bin"].apply(lambda x: x.mid)
    hist_data["bin_label"] = hist_data["bin"].apply(
        lambda x: f"{x.left:.1f} - {x.right:.1f}" if pd.notna(x) else "Unknown"
    )

    fig.add_trace(
        go.Bar(
            x=hist_data["bin_center"],
            y=hist_data["count"],
            name="User Count",
            marker_color="lightgray",
            opacity=0.6,
            hovertemplate="<b>Range:</b> %{customdata}<br><b>Users:</b> %{y:,}<extra></extra>",
            customdata=hist_data["bin_label"],
            showlegend=True,
        ),
        secondary_y=False,
    )

    # 2. Add churn rate lines per population
    colors = {
        "Shared": "#3498db",  # Blue
        "Train_Only": "#e74c3c",  # Red
        "Val_Only": "#2ecc71",  # Green
    }

    for pop in populations:
        df_pop = df_valid[df_valid[population_col] == pop]

        # Calculate churn rate per bin
        churn_by_bin = (
            df_pop.groupby("bin", observed=True)
            .agg({churn_col: ["mean", "count"]})
            .reset_index()
        )
        churn_by_bin.columns = ["bin", "churn_rate", "count"]
        churn_by_bin["bin_center"] = churn_by_bin["bin"].apply(lambda x: x.mid)
        churn_by_bin["bin_label"] = churn_by_bin["bin"].apply(
            lambda x: f"{x.left:.1f} - {x.right:.1f}" if pd.notna(x) else "Unknown"
        )

        # Mark unstable bins
        churn_by_bin["stable"] = churn_by_bin["count"] >= min_bin_size

        # Plot line
        fig.add_trace(
            go.Scatter(
                x=churn_by_bin["bin_center"],
                y=churn_by_bin["churn_rate"] * 100,  # Convert to percentage
                name=f"{pop} Churn Rate",
                mode="lines+markers",
                line=dict(color=colors.get(pop, "gray"), width=3),
                marker=dict(
                    size=8,
                    symbol=["circle" if s else "x" for s in churn_by_bin["stable"]],
                    line=dict(width=1, color="white"),
                ),
                hovertemplate=(
                    f"<b>{pop}</b><br>"
                    + "<b>Range:</b> %{customdata[0]}<br>"
                    + "<b>Churn Rate:</b> %{y:.2f}%<br>"
                    + "<b>Sample Size:</b> %{customdata[1]:,}<br>"
                    + "<b>Status:</b> %{customdata[2]}<extra></extra>"
                ),
                customdata=np.column_stack(
                    [
                        churn_by_bin["bin_label"],
                        churn_by_bin["count"],
                        [
                            "Stable" if s else "⚠️ Small Sample"
                            for s in churn_by_bin["stable"]
                        ],
                    ]
                ),
                showlegend=True,
            ),
            secondary_y=True,
        )

    # Configure layout
    if title is None:
        title = (
            f'<b>{feature.replace("_", " ").title()}</b> vs Churn Rate by Population'
        )

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        template="plotly_white",
        bargap=0.1,
    )

    # Update axes
    fig.update_xaxes(
        title_text=feature.replace("_", " ").title(),
        showgrid=True,
        gridwidth=1,
        gridcolor="lightgray",
    )

    fig.update_yaxes(title_text="<b>User Count</b>", secondary_y=False, showgrid=False)

    fig.update_yaxes(
        title_text="<b>Churn Rate (%)</b>",
        secondary_y=True,
        showgrid=True,
        gridwidth=1,
        gridcolor="lightgray",
        rangemode="tozero",
    )

    return fig


def create_interactive_metric_explorer(df, continuous_features=None):
    """
    Creates an interactive widget-based explorer for continuous metrics vs churn.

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

    bins_slider = widgets.IntSlider(
        value=25,
        min=10,
        max=50,
        step=5,
        description="Bins:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    outlier_lower = widgets.IntSlider(
        value=5,
        min=0,
        max=20,
        step=1,
        description="Lower %ile:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    outlier_upper = widgets.IntSlider(
        value=95,
        min=80,
        max=100,
        step=1,
        description="Upper %ile:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
    )

    min_sample_slider = widgets.IntSlider(
        value=50,
        min=10,
        max=200,
        step=10,
        description="Min Sample:",
        style={"description_width": "120px"},
        layout=widgets.Layout(width="400px"),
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
                print("📊 Plot hidden. Click 'Show Plot' to display.")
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
                fig = plot_metric_vs_churn_multi_population(
                    df=df,
                    feature=feature_dropdown.value,
                    bins=bins_slider.value,
                    outlier_percentile=(outlier_lower.value, outlier_upper.value),
                    min_bin_size=min_sample_slider.value,
                    populations=selected_pops,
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
            widgets.HTML("<h3>📊 Interactive Metric Explorer</h3>"),
            widgets.HTML("<hr>"),
            widgets.HTML("<b>Feature Selection:</b>"),
            feature_dropdown,
            widgets.HTML("<br><b>Binning & Outlier Control:</b>"),
            widgets.HBox([bins_slider, min_sample_slider]),
            widgets.HBox([outlier_lower, outlier_upper]),
            widgets.HTML("<br><b>Population Segments:</b>"),
            widgets.HBox([pop_shared, pop_train, pop_val]),
            widgets.HTML("<br><b>Actions:</b>"),
            widgets.HBox([update_button, show_plot]),
            widgets.HTML("<hr>"),
        ],
        layout=widgets.Layout(padding="10px", border="2px solid #ddd"),
    )

    # Display
    display(controls_box)
    display(output)

    # Initial plot
    update_plot()
