import numpy as np
import pandas as pd
import plotly.graph_objects as go
from ipywidgets import Output, clear_output, display, widgets


def plot_risk_band_heatmap(
    df,
    feature,
    population_col="population",
    churn_col="is_churn",
    bins=10,
    outlier_percentile=(1, 99),
    min_bin_size=30,
    populations=None,
    title=None,
    figsize=(1200, 600),
    colorscale="Blues",
):
    """
    Creates a risk band heatmap showing churn rate intensity across:
    - X-axis: Binned continuous variable
    - Y-axis: Population segments
    - Cell color: Churn rate (with blue shades by default)
    - Annotations: Churn rate % and sample size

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
        (lower, upper) percentiles to clip outliers
    min_bin_size : int
        Minimum samples per bin to mark as unstable
    populations : list
        List of population values to analyze. If None, uses all unique values
    title : str
        Custom title. If None, auto-generated
    figsize : tuple
        (width, height) in pixels
    colorscale : str
        Plotly colorscale name (default: 'Blues')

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

    # Get bin labels
    bin_labels = sorted(df_valid["bin"].dropna().unique())
    bin_label_strs = [f"{b.left:.1f}-{b.right:.1f}" for b in bin_labels]

    # Initialize matrix for heatmap
    churn_matrix = []
    count_matrix = []
    annotation_matrix = []

    # Calculate churn rate for each population x bin combination
    for pop in populations:
        df_pop = df_valid[df_valid[population_col] == pop]

        churn_row = []
        count_row = []
        annotation_row = []

        for bin_val in bin_labels:
            df_bin = df_pop[df_pop["bin"] == bin_val]

            if len(df_bin) > 0:
                churn_rate = df_bin[churn_col].mean() * 100  # Convert to percentage
                count = len(df_bin)

                # Create annotation text
                if count >= min_bin_size:
                    annotation = f"{churn_rate:.1f}%<br>n={count:,}"
                else:
                    annotation = f"{churn_rate:.1f}%<br>n={count:,}<br>⚠️"

                churn_row.append(churn_rate)
                count_row.append(count)
                annotation_row.append(annotation)
            else:
                churn_row.append(np.nan)
                count_row.append(0)
                annotation_row.append("No data")

        churn_matrix.append(churn_row)
        count_matrix.append(count_row)
        annotation_matrix.append(annotation_row)

    # Create heatmap
    fig = go.Figure(
        data=go.Heatmap(
            z=churn_matrix,
            x=bin_label_strs,
            y=populations,
            text=annotation_matrix,
            texttemplate="%{text}",
            textfont={"size": 12, "color": "white"},
            colorscale=colorscale,
            colorbar=dict(
                title=dict(text="Churn Rate (%)", side="right"),
                tickmode="linear",
                tick0=0,
                dtick=10,
            ),
            hovertemplate=(
                "<b>Population:</b> %{y}<br>"
                + "<b>Range:</b> %{x}<br>"
                + "<b>Churn Rate:</b> %{z:.2f}%<br>"
                + "<extra></extra>"
            ),
            zmid=None,  # Auto-center
            zmin=0,
            zmax=None,  # Auto-scale to max value
        )
    )

    # Configure layout
    if title is None:
        title = f'<b>Risk Band Heatmap:</b> {feature.replace("_", " ").title()} vs Churn Rate'

    fig.update_layout(
        title=dict(text=title, x=0.5, xanchor="center", font=dict(size=18)),
        width=figsize[0],
        height=figsize[1],
        xaxis=dict(
            title=f'<b>{feature.replace("_", " ").title()} Range</b>',
            side="bottom",
            tickangle=-45,
        ),
        yaxis=dict(
            title="<b>Population Segment</b>",
            autorange="reversed",  # Put first population at top
        ),
        template="plotly_white",
        font=dict(size=12),
    )

    return fig


# ============================================================================
# INTERACTIVE WIDGET WRAPPER FOR RISK BAND HEATMAP
# ============================================================================


def create_interactive_risk_heatmap(df, continuous_features=None):
    """
    Creates an interactive widget-based explorer for risk band heatmaps.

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
        value=10,
        min=5,
        max=20,
        step=1,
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

    # Color scheme dropdown
    colorscale_dropdown = widgets.Dropdown(
        options=["Blues", "Purples", "Greens", "Reds", "YlOrRd", "RdYlGn_r", "Viridis"],
        value="Blues",
        description="Color Scheme:",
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
                print("🔥 Heatmap hidden. Click 'Show Plot' to display.")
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
                fig = plot_risk_band_heatmap(
                    df=df,
                    feature=feature_dropdown.value,
                    bins=bins_slider.value,
                    outlier_percentile=(outlier_lower.value, outlier_upper.value),
                    min_bin_size=min_sample_slider.value,
                    populations=selected_pops,
                    colorscale=colorscale_dropdown.value,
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
            widgets.HTML("<h3>🔥 Risk Band Heatmap Explorer</h3>"),
            widgets.HTML("<hr>"),
            widgets.HTML("<b>Feature Selection:</b>"),
            feature_dropdown,
            widgets.HTML("<br><b>Binning & Outlier Control:</b>"),
            widgets.HBox([bins_slider, min_sample_slider]),
            widgets.HBox([outlier_lower, outlier_upper]),
            widgets.HTML("<br><b>Visual Settings:</b>"),
            colorscale_dropdown,
            widgets.HTML("<br><b>Population Segments:</b>"),
            widgets.HBox([pop_shared, pop_train, pop_val]),
            widgets.HTML("<br><b>Actions:</b>"),
            widgets.HBox([update_button, show_plot]),
            widgets.HTML("<hr>"),
            widgets.HTML("<small><i>⚠️ = Sample size below threshold</i></small>"),
        ],
        layout=widgets.Layout(padding="10px", border="2px solid #ddd"),
    )

    # Display
    display(controls_box)
    display(output)
