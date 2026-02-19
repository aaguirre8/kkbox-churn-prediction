"""Diagnose page for the Churn Analysis application.

This module provides tools for diagnosing churn patterns and analyzing
customer behavior over time.
"""

import json
import time
from typing import Optional

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st
from config import BASE_URL, FLOW_ID


def fetch_diagnose_results_from_api(
    flow_id: str, analysis_type: str, max_retries: int = 10, retry_interval: int = 2
) -> Optional[dict]:
    """Fetch diagnose results from API with retry logic.

    Args:
        flow_id: The flow ID to fetch results for
        analysis_type: The analysis type (e.g., "time_based", "distribution")
        max_retries: Maximum number of retry attempts (default: 10)
        retry_interval: Time between retries in seconds (default: 2)

    Returns:
        Dictionary with diagnose results if successful, None otherwise
    """
    # Retry logic
    for attempt in range(1, max_retries + 1):
        try:
            # Get flow data from API
            response = requests.get(
                f"{BASE_URL}/{flow_id}",
                headers={"Content-Type": "application/json"},
                timeout=10,
            )
            response.raise_for_status()
            response_data = response.json()

            # Navigate to diagnose results
            diagnose_data = (
                response_data.get("data", {}).get("computed", {}).get("diagnose", {})
            )

            if not diagnose_data:
                if attempt < max_retries:
                    time.sleep(retry_interval)
                    continue
                else:
                    st.warning(f"⚠️ No diagnose data found after {max_retries} attempts")
                    return None

            # Get the specific analysis type data
            analysis_data = diagnose_data.get(analysis_type, {})

            if not analysis_data:
                if attempt < max_retries:
                    time.sleep(retry_interval)
                    continue
                else:
                    st.warning(
                        f"⚠️ No {analysis_type} data found after {max_retries} attempts"
                    )
                    return None

            # Check if results are available (job completed)
            status = analysis_data.get("status")

            if status == "completed" and "result" in analysis_data:
                # Return the result (note: singular, not plural)
                return analysis_data.get("result")
            elif status == "failed":
                st.error(
                    f"❌ Analysis job failed: {analysis_data.get('message', 'Unknown error')}"
                )
                return None
            elif status in ["submitted", "running", "pending"]:
                # Job still running, retry
                if attempt < max_retries:
                    time.sleep(retry_interval)
                    continue
            else:
                st.warning(
                    f"⏱️ Job still {status} after {max_retries} attempts. "
                    "Please wait and refresh the page."
                )
                return None
            if attempt < max_retries:
                time.sleep(retry_interval)
                continue
            else:
                st.warning(f"⚠️ Unknown status after {max_retries} attempts: {status}")
            return None

        except requests.exceptions.RequestException as e:
            if attempt < max_retries:
                time.sleep(retry_interval)
                continue
            else:
                st.error(f"❌ Error fetching results from API: {str(e)}")
            return None
        except Exception as e:
            st.error(f"❌ Unexpected error: {str(e)}")
            return None

    return None


def update_diagnose_results(results: dict) -> bool:
    """Update the API with formatted diagnose results using GET-merge-PATCH pattern.

    Args:
        results: Dictionary containing the diagnose results to update

    Returns:
        True if successful, False otherwise
    """
    try:
        # Step 1: GET current flow state
        get_response = requests.get(
            f"{BASE_URL}/{FLOW_ID}",
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        get_response.raise_for_status()
        current_flow = get_response.json()

        # Step 2: Merge new results locally
        if "computed" not in current_flow.get("data", {}):
            current_flow["data"] = {"computed": {}}

        if "diagnose" not in current_flow["data"]["computed"]:
            current_flow["data"]["computed"]["diagnose"] = {}

        # Merge the time_based results
        if "time_based" not in current_flow["data"]["computed"]["diagnose"]:
            current_flow["data"]["computed"]["diagnose"]["time_based"] = {}

        current_flow["data"]["computed"]["diagnose"]["time_based"]["results"] = results

        # Add formatted values
        current_flow["data"]["computed"]["diagnose"]["time_based"]["formatted"] = {
            "highest_churn": max(results.get("rates", [0])),
            "lowest_churn": min(results.get("rates", [0])),
        }

        # Step 3: PATCH the complete diagnose structure back
        patch_response = requests.patch(
            f"{BASE_URL}/{FLOW_ID}",
            json={
                "computed": {"diagnose": current_flow["data"]["computed"]["diagnose"]}
            },
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        patch_response.raise_for_status()

        return True

    except Exception as e:
        st.warning(f"⚠️ Could not update API with results: {str(e)}")
        return False


def fetch_graph_values() -> Optional[pd.DataFrame]:
    """Fetch churn over time data from API results and prepare for plotting.

    Returns:
        DataFrame with churn values over time if successful, None otherwise.
    """
    try:
        # Get results from session state (loaded from API)
        results = st.session_state.get("diagnose_results")

        if not results:
            st.warning("⚠️ No diagnose results available. Please refresh the page.")
            return None

        # Extract data from results
        # Expected structure from backend:
        # {
        #   "periods": ["2022-01", "2022-02", ...],
        #   "rates": [0.0, 0.12195, ...],
        #   "target_counts": [0, 5, ...],
        #   "total_counts": [1, 41, ...],
        #   "average_churn_rate": 0.061,
        #   "highest_churn": {...},
        #   "lowest_churn": {...}
        # }
        periods = results.get("periods")
        rates = results.get("rates")

        if not periods or not rates:
            st.warning("⚠️ No churn over time data found in results.")
            return None

        # Create DataFrame - keep periods as strings for categorical x-axis
        df = pd.DataFrame(
            {
                "period": periods,  # Original period strings like "2022-01"
                "membership_expire_month": periods,  # Use string periods for x-axis
                "is_churn": rates,
                "target_counts": results.get("target_counts", [None] * len(periods)),
                "total_counts": results.get("total_counts", [None] * len(periods)),
            }
        )

        return df

    except Exception as e:
        st.error(f"❌ Error loading graph data: {str(e)}")
        return None


def fetch_plot_types() -> Optional[list[str]]:
    """Get available plot types.

    Returns:
        A list of plot type names.
    """
    # Return available plot types for analysis
    return [
        "Distribution Analysis",
        "Time Series Analysis",
        "Cohort Analysis",
        "Feature Correlation",
    ]


# Header
st.title("Diagnose")
st.markdown("---")

# Add refresh button in the header
col1, col2 = st.columns([6, 1])
with col2:
    if st.button("🔄 Refresh", use_container_width=True, help="Refresh the page"):
        # Clear any cached analysis results
        st.cache_data.clear()
        st.rerun()

st.write("")

# Check if required data is loaded
if "df_eda" not in st.session_state:
    st.warning("⚠️ Please load a dataset and select a cohort definition variable first.")
    st.info("👈 Go to **Step 2: Dataset** to get started")
    st.stop()

if "cohort_definition_variable" not in st.session_state:
    st.warning("⚠️ Please select a cohort definition variable first.")
    st.info("👈 Go to **Step 2: Dataset** to select a variable")
    st.stop()

# Display current configuration
df_eda = st.session_state["df_eda"]
cohort_var = st.session_state["cohort_definition_variable"]

# Trigger diagnose job on page load (only once per session)
if "diagnose_job_id" not in st.session_state:
    try:
        with st.spinner("Initializing churn trend analysis..."):
            # Trigger the time-based categorical analysis for churn rate over time
            response = requests.patch(
                f"{BASE_URL}/{FLOW_ID}",
                json={
                    "computed": {
                        "diagnose": {
                            "analysis_type": "time_based",
                            "analysis_config": {
                                "analysis_type": "categorical_over_time",
                                "time_column": cohort_var,  # Use the cohort variable
                                "categorical_column": "is_churn",
                                "granularity": "monthly",
                                "target_value": "1",  # Track churn (is_churn=1)
                            },
                        }
                    }
                },
                headers={"Content-Type": "application/json"},
                timeout=60,
            )
            response.raise_for_status()

            # Fetch results from API (poll every 2 seconds, 10 tries)
            time_based_results = fetch_diagnose_results_from_api(
                FLOW_ID, "time_based", max_retries=10, retry_interval=2
            )
            if time_based_results:
                st.session_state["diagnose_results"] = time_based_results
                st.session_state["diagnose_job_id"] = "completed"
                st.success("✅ Churn trend analysis completed!")
            else:
                st.warning(
                    "⚠️ Could not fetch diagnose results from API after 10 attempts"
                )

    except requests.exceptions.RequestException as e:
        st.error(f"❌ Error triggering diagnose: {str(e)}")

# Display status message
if df_eda is not None and cohort_var:
    st.success(
        f"✅ **Ready for Analysis**\n\n"
        f"📊 Dataset: {len(df_eda):,} rows × {len(df_eda.columns)} columns\n\n"
        f"📅 Cohort Variable: {cohort_var}"
    )
else:
    st.success(f"✅ **Ready for Analysis**\n\n" f"📊 Using results from backend")

st.write("")
st.write("")

# Create tabs for different analysis sections
tab1, tab2 = st.tabs(["Data Analysis", "Imbalance Detection"])

with tab1:
    st.write("")
    st.subheader("Analyze churn patterns and customer behavior")
    st.write("")

    # Analysis type toggles
    st.markdown("**Select Analysis Type**")
    cols = st.columns(5)

    with cols[0]:
        churn_trend = st.toggle("Churn Trend", value=True, key="toggle_churn_trend")
    with cols[1]:
        metric_dist = st.toggle("Metric Distribution", key="toggle_metric_dist")
    with cols[2]:
        category_breakdown = st.toggle("Category Breakdown", key="toggle_category")
    with cols[3]:
        correlation = st.toggle("Correlation Explorer", key="toggle_correlation")
    with cols[4]:
        segment = st.toggle("Segment Crosstab", key="toggle_segment")

    # Determine selected analysis
    if churn_trend:
        selected_analysis = "Churn Trend"
    elif metric_dist:
        selected_analysis = "Metric Distribution"
    elif category_breakdown:
        selected_analysis = "Category Breakdown"
    elif correlation:
        selected_analysis = "Correlation Explorer"
    elif segment:
        selected_analysis = "Segment Crosstab"
    else:
        selected_analysis = "Churn Trend"

    st.write("")

    # Metric Distribution section
    if metric_dist:
        st.markdown("#### Metric Distribution")

        # Get numerical columns from dataframe
        df_eda = st.session_state.get("df_eda")
        if df_eda is not None:
            # Get numerical columns excluding user_id and target
            numerical_cols = df_eda.select_dtypes(
                include=["int64", "float64"]
            ).columns.tolist()

            # Remove user_id and is_churn if present
            numerical_cols = [
                col for col in numerical_cols if col not in ["user_id", "is_churn"]
            ]

            if numerical_cols:
                # Add blank default option
                options = [""] + numerical_cols

                selected_metric = st.selectbox(
                    "Select metric to analyze:",
                    options=options,
                    index=0,  # Default to blank
                    key="selected_metric_distribution",
                )

                # Trigger analysis only when a column is selected (not blank)
                if selected_metric and selected_metric != "":
                    # Check if we need to fetch new data (column changed)
                    cached_metric = st.session_state.get("metric_dist_column")

                    if cached_metric != selected_metric:
                        # ========== COMMENTED OUT: API CALLS ==========
                        # try:
                        #     # Step 1: Trigger the analysis job
                        #     response = requests.patch(
                        #         f"{BASE_URL}/{FLOW_ID}",
                        #         json={
                        #             "computed": {
                        #                 "diagnose": {
                        #                     "analysis_type": "distribution",
                        #                     "analysis_config": {
                        #                         "analysis_type": "univariate_numerical",
                        #                         "column": selected_metric,
                        #                         "bins": 5,
                        #                     },
                        #                 }
                        #             }
                        #         },
                        #         headers={"Content-Type": "application/json"},
                        #         timeout=10,
                        #     )
                        #     response.raise_for_status()
                        #
                        #     # Step 2: Fetch results from API
                        #     with st.spinner("Analyzing distribution..."):
                        #         # Poll every 2 seconds, 5 tries
                        #         distribution_results = fetch_diagnose_results_from_api(
                        #             FLOW_ID,
                        #             "distribution",
                        #             max_retries=5,
                        #             retry_interval=2,
                        #         )
                        #
                        #     # Step 3: Store results in session state
                        #     if distribution_results:
                        #         st.session_state["metric_dist_results"] = (
                        #             distribution_results
                        #         )
                        #         st.session_state["metric_dist_column"] = selected_metric
                        #         st.success(
                        #             f"✅ Analysis complete for: {selected_metric}"
                        #         )
                        #     else:
                        #         st.warning(
                        #             "⚠️ Could not fetch distribution results from API after 5 attempts"
                        #         )
                        #
                        # except requests.exceptions.RequestException as e:
                        #     st.error(f"❌ Error triggering analysis: {str(e)}")
                        # ========== END COMMENTED OUT ==========

                        # LOCAL COMPUTATION: Compute distribution from session state dataframe
                        try:
                            with st.spinner("Analyzing distribution..."):
                                import numpy as np

                                # Get the column data and churn labels
                                column_data = df_eda[selected_metric]
                                churn_data = df_eda["is_churn"]

                                # Create a combined dataframe (drop rows where metric is NaN)
                                combined_df = pd.DataFrame(
                                    {"metric": column_data, "is_churn": churn_data}
                                ).dropna(subset=["metric"])

                                # Compute histogram with 5 bins
                                counts, bin_edges = np.histogram(
                                    combined_df["metric"], bins=5
                                )

                                # Calculate bin centers
                                bin_centers = [
                                    (bin_edges[i] + bin_edges[i + 1]) / 2
                                    for i in range(len(bin_edges) - 1)
                                ]

                                # Calculate churn rate per bin
                                churn_rates = []
                                for i in range(len(bin_edges) - 1):
                                    # Get users in this bin
                                    mask = (combined_df["metric"] >= bin_edges[i]) & (
                                        combined_df["metric"] < bin_edges[i + 1]
                                    )

                                    # For the last bin, include the right edge
                                    if i == len(bin_edges) - 2:
                                        mask = (
                                            combined_df["metric"] >= bin_edges[i]
                                        ) & (combined_df["metric"] <= bin_edges[i + 1])

                                    bin_data = combined_df[mask]

                                    # Calculate churn rate (handle empty bins)
                                    if len(bin_data) > 0:
                                        # Convert is_churn to numeric if it's not already
                                        churn_col = pd.to_numeric(
                                            bin_data["is_churn"], errors="coerce"
                                        )
                                        churn_rate = churn_col.mean()
                                    else:
                                        churn_rate = 0.0

                                    churn_rates.append(churn_rate)

                                # Create results dictionary with churn rates
                                distribution_results = {
                                    "bin_centers": bin_centers,
                                    "bin_edges": bin_edges.tolist(),
                                    "counts": counts.tolist(),
                                    "churn_rates": churn_rates,  # NEW: proportion (0-1)
                                }

                                # Store results in session state
                                st.session_state["metric_dist_results"] = (
                                    distribution_results
                                )
                                st.session_state["metric_dist_column"] = selected_metric
                                st.success(
                                    f"✅ Analysis complete for: {selected_metric}"
                                )

                        except Exception as e:
                            st.error(f"❌ Error computing distribution: {str(e)}")

                # Display results if available in session state
                if "metric_dist_results" in st.session_state and selected_metric:
                    distribution_results = st.session_state["metric_dist_results"]
                    cached_metric = st.session_state["metric_dist_column"]

                    if cached_metric == selected_metric:
                        # Add toggle for percentage vs proportion display
                        churn_display_format = st.radio(
                            "Churn Rate Display:",
                            options=["Percentage (%)", "Proportion (0-1)"],
                            index=0,
                            horizontal=True,
                            key=f"churn_format_{selected_metric}",
                        )

                        # Check if we have churn rates (new dual-axis chart)
                        if "churn_rates" in distribution_results:
                            # DUAL-AXIS CHART with User Count + Churn Rate
                            fig = go.Figure()

                            # Get data
                            x_values = distribution_results.get("bin_centers", [])
                            counts = distribution_results.get("counts", [])
                            churn_rates = distribution_results.get("churn_rates", [])

                            # Convert churn rates based on selected format
                            if churn_display_format == "Percentage (%)":
                                churn_display = [rate * 100 for rate in churn_rates]
                                churn_label = "Churn Rate (%)"
                                churn_format = ".1f"
                                churn_suffix = "%"
                            else:
                                churn_display = churn_rates
                                churn_label = "Churn Rate (Proportion)"
                                churn_format = ".3f"
                                churn_suffix = ""

                            # Add bar chart for user counts (left y-axis)
                            fig.add_trace(
                                go.Bar(
                                    x=x_values,
                                    y=counts,
                                    name="User Count",
                                    marker=dict(
                                        color="#1f77b4",
                                        line=dict(color="#ffffff", width=1),
                                    ),
                                    yaxis="y",
                                    hovertemplate=(
                                        f"<b>{selected_metric}:</b> %{{x:.2f}}<br>"
                                        "<b>User Count:</b> %{y}<br>"
                                        "<extra></extra>"
                                    ),
                                )
                            )

                            # Add line chart for churn rate (right y-axis)
                            fig.add_trace(
                                go.Scatter(
                                    x=x_values,
                                    y=churn_display,
                                    name=churn_label,
                                    mode="lines+markers",
                                    line=dict(color="#ff7f0e", width=3),
                                    marker=dict(size=8, color="#ff7f0e"),
                                    yaxis="y2",
                                    hovertemplate=(
                                        f"<b>{selected_metric}:</b> %{{x:.2f}}<br>"
                                        f"<b>{churn_label}:</b> %{{y:{churn_format}}}{churn_suffix}<br>"
                                        "<extra></extra>"
                                    ),
                                )
                            )

                            # Update layout for dual-axis
                            fig.update_layout(
                                title=f"Distribution & Churn Rate: {selected_metric}",
                                xaxis=dict(
                                    title=selected_metric,
                                    type="linear",
                                ),
                                yaxis=dict(
                                    title="User Count",
                                    rangemode="tozero",
                                    side="left",
                                ),
                                yaxis2=dict(
                                    title=churn_label,
                                    rangemode="tozero",
                                    overlaying="y",
                                    side="right",
                                ),
                                height=500,
                                template="plotly_white",
                                showlegend=True,
                                legend=dict(
                                    orientation="h",
                                    yanchor="bottom",
                                    y=1.02,
                                    xanchor="right",
                                    x=1,
                                ),
                                bargap=0.1,
                                margin=dict(l=50, r=50, t=80, b=50),
                            )

                        else:
                            # FALLBACK: Original single-axis histogram (for backward compatibility)
                            fig = go.Figure()

                            # Handle different result structures
                            if (
                                "bin_centers" in distribution_results
                                and "counts" in distribution_results
                            ):
                                # Bar chart using bin centers
                                fig.add_trace(
                                    go.Bar(
                                        x=distribution_results["bin_centers"],
                                        y=distribution_results["counts"],
                                        name=selected_metric,
                                        marker=dict(
                                            color="#1f77b4",
                                            line=dict(color="#ffffff", width=1),
                                        ),
                                    )
                                )
                            elif (
                                "bin_edges" in distribution_results
                                and "counts" in distribution_results
                            ):
                                # Bar chart using bin edges (use midpoints)
                                bin_edges = distribution_results["bin_edges"]
                                bin_midpoints = [
                                    (bin_edges[i] + bin_edges[i + 1]) / 2
                                    for i in range(len(bin_edges) - 1)
                                ]
                                fig.add_trace(
                                    go.Bar(
                                        x=bin_midpoints,
                                        y=distribution_results["counts"],
                                        name=selected_metric,
                                        marker=dict(
                                            color="#1f77b4",
                                            line=dict(color="#ffffff", width=1),
                                        ),
                                    )
                                )
                            elif (
                                "categories" in distribution_results
                                and "counts" in distribution_results
                            ):
                                # Bar chart for categorical data
                                fig.add_trace(
                                    go.Bar(
                                        x=distribution_results["categories"],
                                        y=distribution_results["counts"],
                                        name=selected_metric,
                                        marker_color="#1f77b4",
                                    )
                                )
                            elif "values" in distribution_results:
                                # Histogram for raw values
                                fig.add_trace(
                                    go.Histogram(
                                        x=distribution_results["values"],
                                        name=selected_metric,
                                        marker_color="#1f77b4",
                                        opacity=0.75,
                                    )
                                )

                            fig.update_layout(
                                title=f"Distribution of {selected_metric}",
                                xaxis_title=selected_metric,
                                yaxis_title="Count",
                                height=500,
                                template="plotly_white",
                                showlegend=False,
                                bargap=0.1,
                                margin=dict(l=50, r=40, t=60, b=50),
                                xaxis=dict(
                                    type="linear",
                                ),
                                yaxis=dict(
                                    rangemode="tozero",
                                ),
                            )

                        st.plotly_chart(
                            fig,
                            use_container_width=True,
                            key=f"dist_{selected_metric}",
                        )

                st.write("")
            else:
                st.warning(
                    "⚠️ No numerical columns available for distribution analysis."
                )
        else:
            st.warning("⚠️ Dataset not loaded.")

        st.write("")

    # Category Breakdown Section
    if category_breakdown:
        st.markdown("#### Category Breakdown")

        # Get categorical columns from dataframe
        df_eda = st.session_state.get("df_eda")
        if df_eda is not None:
            # Get categorical columns (object, category, and boolean dtypes)
            categorical_cols = df_eda.select_dtypes(
                include=["object", "category", "bool"]
            ).columns.tolist()

            # Remove user_id and target variable if present
            categorical_cols = [
                col
                for col in categorical_cols
                if col
                not in ["user_id", "is_churn", st.session_state.get("target_variable")]
            ]

            if categorical_cols:
                # Add blank default option
                options = [""] + categorical_cols

                selected_category = st.selectbox(
                    "Select category to analyze:",
                    options=options,
                    index=0,  # Default to blank
                    key="selected_category_breakdown",
                )

                # Trigger analysis only when a category is selected (not blank)
                if selected_category and selected_category != "":
                    # Check if we need to fetch new data (column changed)
                    cached_category = st.session_state.get("category_breakdown_column")

                    if cached_category != selected_category:
                        # ========== COMMENTED OUT: API CALLS ==========
                        # try:
                        #     # Step 1: Trigger the analysis job
                        #     response = requests.patch(
                        #         f"{BASE_URL}/{FLOW_ID}",
                        #         json={
                        #             "computed": {
                        #                 "diagnose": {
                        #                     "analysis_type": "distribution",
                        #                     "analysis_config": {
                        #                         "analysis_type": "univariate_categorical",
                        #                         "column": selected_category,
                        #                     },
                        #                 }
                        #             }
                        #         },
                        #         headers={"Content-Type": "application/json"},
                        #         timeout=10,
                        #     )
                        #     response.raise_for_status()
                        #
                        #     # Step 2: Fetch results from API
                        #     with st.spinner("Analyzing category breakdown..."):
                        #         # Poll every 2 seconds, 5 tries
                        #         category_results = fetch_diagnose_results_from_api(
                        #             FLOW_ID,
                        #             "distribution",
                        #             max_retries=5,
                        #             retry_interval=2,
                        #         )
                        #
                        #     # Step 3: Store results in session state
                        #     if category_results:
                        #         st.session_state["category_breakdown_results"] = (
                        #             category_results
                        #         )
                        #         st.session_state["category_breakdown_column"] = (
                        #             selected_category
                        #         )
                        #         st.success(
                        #             f"✅ Analysis complete for: {selected_category}"
                        #         )
                        #     else:
                        #         st.warning(
                        #             "⚠️ Could not fetch category breakdown results from API after 5 attempts"
                        #         )
                        #
                        # except requests.exceptions.RequestException as e:
                        #     st.error(f"❌ Error triggering analysis: {str(e)}")
                        # ========== END COMMENTED OUT ==========

                        # LOCAL COMPUTATION: Compute category breakdown from session state dataframe
                        try:
                            with st.spinner("Analyzing category breakdown..."):
                                # Get the column data and churn labels
                                category_data = df_eda[selected_category]
                                churn_data = df_eda["is_churn"]

                                # Create a combined dataframe
                                combined_df = pd.DataFrame(
                                    {"category": category_data, "is_churn": churn_data}
                                )

                                # Get value counts for the selected category
                                value_counts = combined_df["category"].value_counts()

                                # Calculate churn rate per category
                                churn_rates = []
                                categories = value_counts.index.tolist()

                                for category in categories:
                                    # Get users in this category
                                    category_mask = combined_df["category"] == category
                                    category_df = combined_df[category_mask]

                                    # Calculate churn rate
                                    if len(category_df) > 0:
                                        # Convert is_churn to numeric if it's not already
                                        churn_col = pd.to_numeric(
                                            category_df["is_churn"], errors="coerce"
                                        )
                                        churn_rate = churn_col.mean()
                                    else:
                                        churn_rate = 0.0

                                    churn_rates.append(churn_rate)

                                # Create results dictionary with churn rates
                                category_results = {
                                    "categories": categories,
                                    "counts": value_counts.values.tolist(),
                                    "churn_rates": churn_rates,  # NEW: proportion (0-1)
                                }

                                # Store results in session state
                                st.session_state["category_breakdown_results"] = (
                                    category_results
                                )
                                st.session_state["category_breakdown_column"] = (
                                    selected_category
                                )
                                st.success(
                                    f"✅ Analysis complete for: {selected_category}"
                                )

                        except Exception as e:
                            st.error(f"❌ Error computing category breakdown: {str(e)}")

                # Display results if available in session state
                if (
                    "category_breakdown_results" in st.session_state
                    and selected_category
                ):
                    category_results = st.session_state["category_breakdown_results"]
                    cached_category = st.session_state["category_breakdown_column"]

                    if cached_category == selected_category:
                        # Add toggle for percentage vs proportion display
                        churn_display_format_cat = st.radio(
                            "Churn Rate Display:",
                            options=["Percentage (%)", "Proportion (0-1)"],
                            index=0,
                            horizontal=True,
                            key=f"churn_format_cat_{selected_category}",
                        )

                        # Check if we have churn rates (new dual-axis chart)
                        if "churn_rates" in category_results:
                            # DUAL-AXIS CHART with User Count + Churn Rate
                            fig = go.Figure()

                            # Get data
                            x_categories = category_results.get("categories", [])
                            counts = category_results.get("counts", [])
                            churn_rates = category_results.get("churn_rates", [])

                            # Convert churn rates based on selected format
                            if churn_display_format_cat == "Percentage (%)":
                                churn_display = [rate * 100 for rate in churn_rates]
                                churn_label = "Churn Rate (%)"
                                churn_format = ".1f"
                                churn_suffix = "%"
                            else:
                                churn_display = churn_rates
                                churn_label = "Churn Rate (Proportion)"
                                churn_format = ".3f"
                                churn_suffix = ""

                            # Add bar chart for user counts (left y-axis)
                            fig.add_trace(
                                go.Bar(
                                    x=x_categories,
                                    y=counts,
                                    name="User Count",
                                    marker=dict(
                                        color="#1f77b4",
                                        line=dict(color="#ffffff", width=1),
                                    ),
                                    yaxis="y",
                                    hovertemplate=(
                                        f"<b>{selected_category}:</b> %{{x}}<br>"
                                        "<b>User Count:</b> %{y}<br>"
                                        "<extra></extra>"
                                    ),
                                )
                            )

                            # Add line chart for churn rate (right y-axis)
                            fig.add_trace(
                                go.Scatter(
                                    x=x_categories,
                                    y=churn_display,
                                    name=churn_label,
                                    mode="lines+markers",
                                    line=dict(color="#ff7f0e", width=3),
                                    marker=dict(size=8, color="#ff7f0e"),
                                    yaxis="y2",
                                    hovertemplate=(
                                        f"<b>{selected_category}:</b> %{{x}}<br>"
                                        f"<b>{churn_label}:</b> %{{y:{churn_format}}}{churn_suffix}<br>"
                                        "<extra></extra>"
                                    ),
                                )
                            )

                            # Update layout for dual-axis
                            fig.update_layout(
                                title=f"Distribution & Churn Rate: {selected_category}",
                                xaxis=dict(
                                    title=selected_category,
                                    type="category",
                                ),
                                yaxis=dict(
                                    title="User Count",
                                    rangemode="tozero",
                                    side="left",
                                ),
                                yaxis2=dict(
                                    title=churn_label,
                                    rangemode="tozero",
                                    overlaying="y",
                                    side="right",
                                ),
                                height=500,
                                template="plotly_white",
                                showlegend=True,
                                legend=dict(
                                    orientation="h",
                                    yanchor="bottom",
                                    y=1.02,
                                    xanchor="right",
                                    x=1,
                                ),
                                bargap=0.1,
                                margin=dict(l=50, r=50, t=80, b=50),
                            )

                        else:
                            # FALLBACK: Original single-axis bar chart (for backward compatibility)
                            fig = go.Figure()

                            # Handle different result structures
                            if (
                                "categories" in category_results
                                and "counts" in category_results
                            ):
                                # Bar chart for categorical data
                                fig.add_trace(
                                    go.Bar(
                                        x=category_results["categories"],
                                        y=category_results["counts"],
                                        name=selected_category,
                                        marker=dict(
                                            color="#1f77b4",
                                            line=dict(color="#ffffff", width=1),
                                        ),
                                    )
                                )
                            elif (
                                "bin_centers" in category_results
                                and "counts" in category_results
                            ):
                                # Bar chart using bin centers
                                fig.add_trace(
                                    go.Bar(
                                        x=category_results["bin_centers"],
                                        y=category_results["counts"],
                                        name=selected_category,
                                        marker=dict(
                                            color="#1f77b4",
                                            line=dict(color="#ffffff", width=1),
                                        ),
                                    )
                                )
                            elif "values" in category_results:
                                # Histogram for raw values
                                fig.add_trace(
                                    go.Histogram(
                                        x=category_results["values"],
                                        name=selected_category,
                                        marker_color="#1f77b4",
                                        opacity=0.75,
                                    )
                                )

                            fig.update_layout(
                                title=f"Distribution of {selected_category}",
                                xaxis_title=selected_category,
                                yaxis_title="Count",
                                height=500,
                                template="plotly_white",
                                showlegend=False,
                                bargap=0.1,
                                margin=dict(l=50, r=40, t=60, b=50),
                                xaxis=dict(
                                    type=(
                                        "category"
                                        if "categories" in category_results
                                        else "linear"
                                    ),
                                ),
                                yaxis=dict(
                                    rangemode="tozero",
                                ),
                            )

                        st.plotly_chart(
                            fig,
                            use_container_width=True,
                            key=f"cat_{selected_category}",
                        )

                st.write("")
            else:
                st.warning("⚠️ No categorical columns available for breakdown analysis.")
        else:
            st.warning("⚠️ Dataset not loaded.")

        st.write("")

    # Correlation Explorer Section
    if correlation:
        st.markdown("#### Correlation Explorer")

        # Get numerical columns from dataframe
        df_eda = st.session_state.get("df_eda")
        if df_eda is not None:
            # Get numerical columns excluding user_id and target
            numerical_cols = df_eda.select_dtypes(
                include=["int64", "float64"]
            ).columns.tolist()

            # Remove user_id and is_churn if present
            numerical_cols = [
                col for col in numerical_cols if col not in ["user_id", "is_churn"]
            ]

            if len(numerical_cols) >= 2:
                # Add blank default option
                options = [""] + numerical_cols

                # Create two columns for the dropdowns
                col1, col2 = st.columns(2)

                with col1:
                    selected_col1 = st.selectbox(
                        "Select first metric:",
                        options=options,
                        index=0,
                        key="selected_corr_col1",
                    )

                with col2:
                    selected_col2 = st.selectbox(
                        "Select second metric:",
                        options=options,
                        index=0,
                        key="selected_corr_col2",
                    )

                # Show confirm button only when both columns are selected
                if (
                    selected_col1
                    and selected_col1 != ""
                    and selected_col2
                    and selected_col2 != ""
                ):
                    # Add confirm button
                    if st.button(
                        "🔍 Analyze Correlation", key="btn_analyze_correlation"
                    ):
                        try:
                            # Step 1: Trigger the analysis job
                            response = requests.patch(
                                f"{BASE_URL}/{FLOW_ID}",
                                json={
                                    "computed": {
                                        "diagnose": {
                                            "analysis_type": "distribution",
                                            "analysis_config": {
                                                "analysis_type": "bivariate_numerical",
                                                "x_column": selected_col1,
                                                "y_column": selected_col2,
                                                "x_bins": 5,
                                                "y_bins": 5,
                                                "churn_column": "is_churn",
                                            },
                                        }
                                    }
                                },
                                headers={"Content-Type": "application/json"},
                                timeout=10,
                            )
                            response.raise_for_status()

                            # Step 2: Fetch results from API
                            with st.spinner("Analyzing correlation..."):
                                # Poll every 2 seconds, 5 tries
                                correlation_results = fetch_diagnose_results_from_api(
                                    FLOW_ID,
                                    "distribution",
                                    max_retries=5,
                                    retry_interval=2,
                                )

                            # Step 3: Store results in session state
                            if correlation_results:
                                st.session_state["correlation_results"] = (
                                    correlation_results
                                )
                                st.session_state["correlation_col1"] = selected_col1
                                st.session_state["correlation_col2"] = selected_col2
                                st.success(
                                    f"✅ Analysis complete: {selected_col1} vs {selected_col2}"
                                )
                            else:
                                st.warning(
                                    "⚠️ Could not fetch correlation results from API after 5 attempts"
                                )

                        except requests.exceptions.RequestException as e:
                            st.error(f"❌ Error triggering analysis: {str(e)}")

                # Display results if available in session state
                if "correlation_results" in st.session_state:
                    correlation_results = st.session_state["correlation_results"]
                    cached_col1 = st.session_state["correlation_col1"]
                    cached_col2 = st.session_state["correlation_col2"]

                    # Create 2D histogram
                    fig = go.Figure()

                    if (
                        "x_bin_edges" in correlation_results
                        and "y_bin_edges" in correlation_results
                        and "counts" in correlation_results
                    ):
                        # Calculate bin centers from edges
                        x_edges = correlation_results["x_bin_edges"]
                        y_edges = correlation_results["y_bin_edges"]

                        x_centers = [
                            (x_edges[i] + x_edges[i + 1]) / 2
                            for i in range(len(x_edges) - 1)
                        ]
                        y_centers = [
                            (y_edges[i] + y_edges[i + 1]) / 2
                            for i in range(len(y_edges) - 1)
                        ]

                        # Convert churn_rate strings to floats
                        # The backend returns strings like "9.6%" which need to be parsed
                        churn_rate_strings = correlation_results["churn_rate"]
                        churn_rate_floats = [
                            [
                                (
                                    float(rate.strip("%")) / 100
                                    if rate and rate != "0.0%"
                                    else 0.0
                                )
                                for rate in row
                            ]
                            for row in churn_rate_strings
                        ]

                        # 2D histogram heatmap with counts
                        fig.add_trace(
                            go.Heatmap(
                                x=x_centers,
                                y=y_centers,
                                # Use counts for color (matching segment crosstab)
                                z=correlation_results["counts"],
                                # Blues colorscale matching segment crosstab
                                colorscale="Blues",
                                colorbar=dict(title="Count"),
                                hovertemplate=f"<b>{cached_col1} (bin):</b> %{{x}}<br>"
                                f"<b>{cached_col2} (bin):</b> %{{y}}<br>"
                                "<b>Users:</b> %{z}<br>"
                                "<b>Churn Rate:</b> %{customdata:.2%}<br>"
                                "<extra></extra>",
                                # Pass churn_rate for hover info
                                customdata=churn_rate_floats,
                            )
                        )

                    fig.update_layout(
                        title=f"Distribution: {cached_col1} vs {cached_col2}",
                        xaxis_title=cached_col1,
                        yaxis_title=cached_col2,
                        height=500,
                        template="plotly_white",
                        margin=dict(l=50, r=40, t=60, b=50),
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                        key=f"corr_{cached_col1}_{cached_col2}",
                    )

                st.write("")
            else:
                st.warning(
                    "⚠️ Need at least 2 numerical columns for correlation analysis."
                )
        else:
            st.warning("⚠️ Dataset not loaded.")

        st.write("")

    # Segment Crosstab Section
    if segment:
        st.markdown("#### Segment Crosstab")

        # Get categorical columns from dataframe
        df_eda = st.session_state.get("df_eda")
        if df_eda is not None:
            # Get categorical columns (object, category, and boolean dtypes)
            categorical_cols = df_eda.select_dtypes(
                include=["object", "category", "bool"]
            ).columns.tolist()

            # Remove user_id and target variable if present
            categorical_cols = [
                col
                for col in categorical_cols
                if col
                not in ["user_id", "is_churn", st.session_state.get("target_variable")]
            ]

            if len(categorical_cols) >= 2:
                # Add blank default option
                options = [""] + categorical_cols

                # Create two columns for the dropdowns
                col1, col2 = st.columns(2)

                with col1:
                    selected_cat1 = st.selectbox(
                        "Select first category:",
                        options=options,
                        index=0,
                        key="selected_segment_cat1",
                    )

                with col2:
                    selected_cat2 = st.selectbox(
                        "Select second category:",
                        options=options,
                        index=0,
                        key="selected_segment_cat2",
                    )

                # Show confirm button only when both categories are selected
                if (
                    selected_cat1
                    and selected_cat1 != ""
                    and selected_cat2
                    and selected_cat2 != ""
                ):
                    # Add confirm button
                    if st.button("🔍 Analyze Segments", key="btn_analyze_segments"):
                        try:
                            # Step 1: Trigger the analysis job
                            response = requests.patch(
                                f"{BASE_URL}/{FLOW_ID}",
                                json={
                                    "computed": {
                                        "diagnose": {
                                            "analysis_type": "distribution",
                                            "analysis_config": {
                                                "analysis_type": "bivariate_categorical",
                                                "row_column": selected_cat1,
                                                "col_column": selected_cat2,
                                                "churn_column": "is_churn",
                                            },
                                        }
                                    }
                                },
                                headers={"Content-Type": "application/json"},
                                timeout=10,
                            )
                            response.raise_for_status()

                            # Step 2: Fetch results from API
                            with st.spinner("Analyzing segments..."):
                                # Poll every 2 seconds, 5 tries
                                segment_results = fetch_diagnose_results_from_api(
                                    FLOW_ID,
                                    "distribution",
                                    max_retries=5,
                                    retry_interval=2,
                                )

                            # Step 3: Store results in session state
                            if segment_results:
                                st.session_state["segment_results"] = segment_results
                                st.session_state["segment_cat1"] = selected_cat1
                                st.session_state["segment_cat2"] = selected_cat2
                                st.success(
                                    f"✅ Analysis complete: {selected_cat1} vs {selected_cat2}"
                                )
                            else:
                                st.warning(
                                    "⚠️ Could not fetch segment results from API after 5 attempts"
                                )

                        except requests.exceptions.RequestException as e:
                            st.error(f"❌ Error triggering analysis: {str(e)}")

                    # Display results if available in session state
                    if "segment_results" in st.session_state:
                        segment_results = st.session_state["segment_results"]
                        selected_cat1 = st.session_state["segment_cat1"]
                        selected_cat2 = st.session_state["segment_cat2"]

                        # Add view selector
                        view_option = st.radio(
                            "Select view:",
                            options=[
                                "Distribution of Users",
                                "Churn Rate by Segment",
                                "3D View",
                            ],
                            index=0,
                            horizontal=True,
                            key="segment_view_selector",
                        )

                        # Parse unicode en-dash in labels (convert to string first)
                        rows = [
                            str(label).replace("\u2013", "-")
                            for label in segment_results["rows"]
                        ]
                        columns_raw = [
                            str(label).replace("\u2013", "-")
                            for label in segment_results["columns"]
                        ]

                        # Sort columns in logical order for age/numeric ranges
                        # Order: <X, X-Y ranges, >Y, unknown
                        def sort_key(col):
                            col_lower = col.lower()
                            if col_lower == "unknown":
                                return (3, 0, col)  # Unknown last
                            elif col.startswith("<"):
                                return (0, 0, col)  # Less than first
                            elif col.startswith(">"):
                                return (
                                    2,
                                    0,
                                    col,
                                )  # Greater than before unknown
                            elif "-" in col:
                                # Extract first number from range
                                try:
                                    first_num = int(col.split("-")[0])
                                    return (
                                        1,
                                        first_num,
                                        col,
                                    )  # Ranges in middle, sorted by first number
                                except:
                                    return (1, 9999, col)
                            else:
                                return (1, 9999, col)  # Other values

                        # Create sorted column indices
                        col_sort_indices = sorted(
                            range(len(columns_raw)),
                            key=lambda i: sort_key(columns_raw[i]),
                        )

                        # Reorder columns and data
                        columns = [columns_raw[i] for i in col_sort_indices]

                        # Reorder counts and churn_rate data
                        counts_reordered = [
                            [row[i] for i in col_sort_indices]
                            for row in segment_results["counts"]
                        ]
                        churn_rate_reordered = [
                            [row[i] for i in col_sort_indices]
                            for row in segment_results["churn_rate"]
                        ]

                        if view_option == "Distribution of Users":
                            # Scenario 1: Heatmap of Counts
                            fig = go.Figure()

                            fig.add_trace(
                                go.Heatmap(
                                    x=columns,
                                    y=rows,
                                    z=counts_reordered,
                                    colorscale="Blues",
                                    colorbar=dict(title="Count"),
                                    hovertemplate=f"<b>{selected_cat1}:</b> %{{y}}<br>"
                                    f"<b>{selected_cat2}:</b> %{{x}}<br>"
                                    "<b>Users:</b> %{z}<br>"
                                    "<extra></extra>",
                                )
                            )

                            fig.update_layout(
                                title=f"Distribution of Users: {selected_cat1} vs {selected_cat2}",
                                xaxis_title=selected_cat2,
                                yaxis_title=selected_cat1,
                                height=500,
                                template="plotly_white",
                                margin=dict(l=50, r=40, t=60, b=50),
                            )

                            st.plotly_chart(
                                fig,
                                use_container_width=True,
                                key=f"seg_dist_{selected_cat1}_{selected_cat2}",
                            )

                        elif view_option == "Churn Rate by Segment":
                            # Scenario 2: Individual Stacked 100% Bar Charts for Each Segment
                            # Convert churn_rate strings to floats (using reordered data)
                            churn_rate_floats = [
                                [
                                    (
                                        float(rate.strip("%")) / 100
                                        if rate and rate != "0.0%"
                                        else 0.0
                                    )
                                    for rate in row
                                ]
                                for row in churn_rate_reordered
                            ]

                            # Create a separate chart for each row (first categorical variable)
                            for i, row_label in enumerate(rows):
                                # Calculate non-churn rate for this row
                                non_churn_rates = [
                                    (1 - rate) * 100 for rate in churn_rate_floats[i]
                                ]
                                churn_rates = [
                                    rate * 100 for rate in churn_rate_floats[i]
                                ]

                                fig = go.Figure()

                                # Add "Did Not Churn" bars
                                fig.add_trace(
                                    go.Bar(
                                        name="Did Not Churn",
                                        x=non_churn_rates,
                                        y=columns,
                                        orientation="h",
                                        marker=dict(color="#5DA5DA"),
                                        text=[f"{val:.1f}%" for val in non_churn_rates],
                                        textposition="inside",
                                        insidetextanchor="middle",
                                        hovertemplate=f"<b>{selected_cat1}:</b> {row_label}<br>"
                                        f"<b>{selected_cat2}:</b> %{{y}}<br>"
                                        "<b>Did Not Churn:</b> %{x:.1f}%<br>"
                                        "<extra></extra>",
                                    )
                                )

                                # Add "Did Churn" bars
                                fig.add_trace(
                                    go.Bar(
                                        name="Did Churn",
                                        x=churn_rates,
                                        y=columns,
                                        orientation="h",
                                        marker=dict(color="#F17CB0"),
                                        text=[f"{val:.1f}%" for val in churn_rates],
                                        textposition="inside",
                                        insidetextanchor="middle",
                                        hovertemplate=f"<b>{selected_cat1}:</b> {row_label}<br>"
                                        f"<b>{selected_cat2}:</b> %{{y}}<br>"
                                        "<b>Did Churn:</b> %{x:.1f}%<br>"
                                        "<extra></extra>",
                                    )
                                )

                                fig.update_layout(
                                    title=f"{selected_cat1}: {row_label}",
                                    xaxis_title="Percentage of Users",
                                    yaxis_title=selected_cat2,
                                    barmode="stack",
                                    height=400,
                                    template="plotly_white",
                                    margin=dict(l=50, r=40, t=60, b=50),
                                    xaxis=dict(range=[0, 100]),
                                    legend=dict(
                                        orientation="h",
                                        yanchor="bottom",
                                        y=1.02,
                                        xanchor="right",
                                        x=1,
                                    ),
                                )

                                st.plotly_chart(
                                    fig,
                                    use_container_width=True,
                                    key=f"seg_churn_{selected_cat1}_{row_label}_{i}",
                                )

                        elif view_option == "3D View":
                            # Scenario 3: 3D Surface Plot
                            # Convert churn_rate strings to floats (using reordered data)
                            churn_rate_floats = [
                                [
                                    (
                                        float(rate.strip("%")) / 100
                                        if rate and rate != "0.0%"
                                        else 0.0
                                    )
                                    for rate in row
                                ]
                                for row in churn_rate_reordered
                            ]

                            fig = go.Figure(
                                data=[
                                    go.Surface(
                                        z=churn_rate_floats,
                                        x=list(range(len(columns))),
                                        y=list(range(len(rows))),
                                        colorscale=[
                                            [0, "#e8f5e9"],  # Very light green
                                            [0.2, "#a5d6a7"],  # Light green
                                            [0.4, "#ffcc80"],  # Light orange
                                            [0.6, "#ff8a65"],  # Orange
                                            [0.8, "#ef5350"],  # Red-orange
                                            [1, "#c62828"],  # Dark red
                                        ],
                                        colorbar=dict(
                                            title="Churn Rate",
                                            tickformat=".0%",
                                        ),
                                        hovertemplate=(
                                            f"<b>{selected_cat1}:</b> %{{customdata[0]}}<br>"
                                            f"<b>{selected_cat2}:</b> %{{customdata[1]}}<br>"
                                            "<b>Churn Rate:</b> %{z:.1%}<br>"
                                            "<extra></extra>"
                                        ),
                                        customdata=[
                                            [
                                                [rows[i], columns[j]]
                                                for j in range(len(columns))
                                            ]
                                            for i in range(len(rows))
                                        ],
                                    )
                                ]
                            )

                            fig.update_layout(
                                title=f"3D Churn Rate View: {selected_cat1} vs {selected_cat2}",
                                scene=dict(
                                    xaxis=dict(
                                        title=selected_cat2,
                                        tickmode="array",
                                        tickvals=list(range(len(columns))),
                                        ticktext=columns,
                                    ),
                                    yaxis=dict(
                                        title=selected_cat1,
                                        tickmode="array",
                                        tickvals=list(range(len(rows))),
                                        ticktext=rows,
                                    ),
                                    zaxis=dict(
                                        title="Churn Rate",
                                        tickformat=".0%",
                                    ),
                                    camera=dict(eye=dict(x=1.5, y=1.5, z=1.3)),
                                ),
                                height=700,
                                template="plotly_white",
                                margin=dict(l=0, r=0, t=60, b=0),
                            )

                            st.plotly_chart(
                                fig,
                                use_container_width=True,
                                key=f"seg_3d_{selected_cat1}_{selected_cat2}",
                            )

                st.write("")
            else:
                st.warning(
                    "⚠️ Need at least 2 categorical columns for segment analysis."
                )
        else:
            st.warning("⚠️ Dataset not loaded.")

        st.write("")

    # Initialize session state
    if "analysis_expander_count" not in st.session_state:
        st.session_state["analysis_expander_count"] = 1
    if "analysis_plot_types" not in st.session_state:
        st.session_state["analysis_plot_types"] = {0: "Churn Rate Over Time"}
    if "show_plot_form" not in st.session_state:
        st.session_state["show_plot_form"] = False

    # Render all expanders dynamically
    for i in range(st.session_state["analysis_expander_count"]):
        plot_type = st.session_state["analysis_plot_types"].get(i, "Unknown")

        # First expander has churn over time chart
        if i == 0 and churn_trend:
            with st.expander("📈 Churn Rate Over Time", expanded=True):
                # Fetch graph data from API results
                graph_df = fetch_graph_values()

                if graph_df is not None and not graph_df.empty:
                    # Create Plotly line chart
                    fig = go.Figure()

                    fig.add_trace(
                        go.Scatter(
                            x=graph_df["membership_expire_month"],
                            y=graph_df["is_churn"],
                            mode="lines+markers",
                            name="Churn Rate",
                            line=dict(color="#1f77b4", width=3),
                            marker=dict(size=8, color="#1f77b4"),
                            hovertemplate="<b>Month:</b> %{x}<br>"
                            + "<b>Churn Rate:</b> %{y:.2%}<br>"
                            + "<extra></extra>",
                        )
                    )

                    fig.update_layout(
                        xaxis_title="Membership Expire Month",
                        yaxis_title="Churn Rate",
                        yaxis_tickformat=".0%",
                        hovermode="x unified",
                        showlegend=True,
                        height=500,
                        template="plotly_white",
                        margin=dict(l=40, r=40, t=40, b=40),
                    )

                    # Display the chart
                    st.plotly_chart(fig, use_container_width=True)

                    # Display summary statistics using backend pre-computed values
                    results = st.session_state.get("diagnose_results", {})
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        avg_churn = results.get(
                            "average_churn_rate", graph_df["is_churn"].mean()
                        )
                        st.metric("Average Churn Rate", f"{avg_churn:.2%}")

                    with col2:
                        highest_churn = results.get("highest_churn", {})
                        max_churn = highest_churn.get(
                            "rate", graph_df["is_churn"].max()
                        )
                        max_period = highest_churn.get("period", "")
                        st.metric(
                            "Highest Churn", f"{max_churn:.2%}", delta=f"↑ {max_period}"
                        )

                    with col3:
                        lowest_churn = results.get("lowest_churn", {})
                        min_churn = lowest_churn.get("rate", graph_df["is_churn"].min())
                        min_period = lowest_churn.get("period", "")
                        st.metric(
                            "Lowest Churn", f"{min_churn:.2%}", delta=f"↓ {min_period}"
                        )
                else:
                    st.warning("⚠️ No data available for churn over time visualization.")
        elif i > 0:
            # Additional expanders with selected plot types
            analysis_var = st.session_state.get("analysis_variables", {}).get(
                i, "Unknown"
            )
            with st.expander(f"📊 {plot_type}: {analysis_var}", expanded=False):
                # Delete button for this expander
                col_delete, col_spacer = st.columns([1, 5])
                with col_delete:
                    if st.button(
                        "🗑️ Remove",
                        key=f"delete_{i}",
                        help="Remove this analysis section",
                    ):
                        # Remove this expander
                        st.session_state["analysis_expander_count"] -= 1
                        # Remove from plot types dictionary
                        if i in st.session_state["analysis_plot_types"]:
                            del st.session_state["analysis_plot_types"][i]
                        # Remove from variables dictionary
                        if (
                            "analysis_variables" in st.session_state
                            and i in st.session_state["analysis_variables"]
                        ):
                            del st.session_state["analysis_variables"][i]
                        # Reorganize indices
                        new_plot_types = {}
                        new_variables = {}
                        new_idx = 0
                        for old_idx in sorted(
                            st.session_state["analysis_plot_types"].keys()
                        ):
                            new_plot_types[new_idx] = st.session_state[
                                "analysis_plot_types"
                            ][old_idx]
                            if (
                                "analysis_variables" in st.session_state
                                and old_idx in st.session_state["analysis_variables"]
                            ):
                                new_variables[new_idx] = st.session_state[
                                    "analysis_variables"
                                ][old_idx]
                            new_idx += 1
                        st.session_state["analysis_plot_types"] = new_plot_types
                        st.session_state["analysis_variables"] = new_variables
                        st.rerun()

                st.write("")

                # Create histogram plot for the selected variable
                if analysis_var != "Unknown" and "df_eda" in st.session_state:
                    df_plot = st.session_state["df_eda"]

                    if (
                        analysis_var in df_plot.columns
                        and "is_churn" in df_plot.columns
                    ):
                        # Create histogram split by churn
                        fig = go.Figure()

                        # Add histogram for non-churned users (is_churn = 0)
                        fig.add_trace(
                            go.Histogram(
                                x=df_plot[df_plot["is_churn"] == 0][analysis_var],
                                name="0",
                                marker_color="#6baed6",
                                opacity=0.75,
                                legendgroup="is_churn",
                                nbinsx=30,
                            )
                        )

                        # Add histogram for churned users (is_churn = 1)
                        fig.add_trace(
                            go.Histogram(
                                x=df_plot[df_plot["is_churn"] == 1][analysis_var],
                                name="1",
                                marker_color="#31a354",
                                opacity=0.75,
                                legendgroup="is_churn",
                                nbinsx=30,
                            )
                        )

                        # Update layout
                        fig.update_layout(
                            title=f"{analysis_var.replace('_', ' ').title()} Distribution vs. Churn",
                            xaxis_title=analysis_var,
                            yaxis_title="Count",
                            barmode="overlay",
                            showlegend=True,
                            legend_title_text="is_churn",
                            height=500,
                            template="plotly_white",
                            margin=dict(l=40, r=40, t=60, b=40),
                        )

                        # Display the histogram
                        st.plotly_chart(fig, use_container_width=True)

                        # Display summary statistics
                        col1, col2, col3 = st.columns(3)

                        with col1:
                            total_count = len(df_plot)
                            st.metric("Total Records", f"{total_count:,}")

                        with col2:
                            churn_count = df_plot["is_churn"].sum()
                            churn_rate = (
                                churn_count / total_count if total_count > 0 else 0
                            )
                            st.metric(
                                "Churned Users",
                                f"{int(churn_count):,}",
                                delta=f"{churn_rate:.2%}",
                            )

                        with col3:
                            non_churn_count = total_count - churn_count
                            st.metric("Active Users", f"{int(non_churn_count):,}")
                    else:
                        st.error(
                            f"❌ Variable '{analysis_var}' or 'is_churn' not found in dataset"
                        )
                else:
                    st.warning("⚠️ No data available for visualization")

    # Show plot type selection form if button was clicked
    if st.session_state["show_plot_form"]:
        st.write("")
        form_container = st.container(border=True)

        with form_container:
            st.markdown("### Select Plot Type")

            # Get plot types
            plot_types = fetch_plot_types()

            if plot_types:
                selected_plot_type = st.selectbox(
                    "Choose the type of visual analysis:",
                    options=[""] + plot_types,
                    key="new_plot_type",
                )

                st.write("")

                # Only show variable selection if plot type is selected
                if selected_plot_type and selected_plot_type != "":
                    # Get available columns from df_eda
                    df_eda = st.session_state.get("df_eda")
                    cohort_var = st.session_state.get("cohort_definition_variable")

                    if df_eda is not None:
                        # Get all columns except cohort variable, is_churn, and user_id
                        available_columns = [
                            col
                            for col in df_eda.columns
                            if col != cohort_var
                            and col != "is_churn"
                            and col != "user_id"
                        ]

                        if available_columns:
                            selected_variable = st.selectbox(
                                "Select variable to analyze:",
                                options=available_columns,
                                key="analysis_variable",
                            )
                        else:
                            st.warning("⚠️ No variables available for analysis")
                            selected_variable = None
                    else:
                        st.error("❌ Dataset not loaded")
                        selected_variable = None
                else:
                    selected_variable = None

                st.write("")
                col1, col2 = st.columns(2)

                with col1:
                    if st.button("✓ Confirm", type="primary", use_container_width=True):
                        if not selected_plot_type or selected_plot_type == "":
                            st.error("❌ Please select a plot type")
                        elif selected_variable is None:
                            st.error("❌ Please select a variable to analyze")
                        else:
                            # Add the new expander with selected plot type and variable
                            new_index = st.session_state["analysis_expander_count"]
                            st.session_state["analysis_plot_types"][
                                new_index
                            ] = selected_plot_type

                            # Store selected variable for this analysis
                            if "analysis_variables" not in st.session_state:
                                st.session_state["analysis_variables"] = {}
                            st.session_state["analysis_variables"][
                                new_index
                            ] = selected_variable

                            st.session_state["analysis_expander_count"] += 1
                            st.session_state["show_plot_form"] = False
                            st.rerun()

                with col2:
                    if st.button("✗ Cancel", use_container_width=True):
                        st.session_state["show_plot_form"] = False
                        st.rerun()
            else:
                st.error("❌ Unable to load plot types from API")
                if st.button("Close"):
                    st.session_state["show_plot_form"] = False
                    st.rerun()

with tab2:
    st.write("")
    st.subheader("Detect data imbalances and adjust if needed")
    st.write("")

    # Check if dataset is loaded
    if "df_eda" in st.session_state:
        df_imbalance = st.session_state["df_eda"]

        if "is_churn" in df_imbalance.columns:
            # Calculate churn distribution
            churn_counts = df_imbalance["is_churn"].value_counts().sort_index()
            total_count = len(df_imbalance)
            churn_percentages = (churn_counts / total_count * 100).round(1)

            # Calculate imbalance ratio
            non_churn = churn_counts.get(0, 0)
            churn = churn_counts.get(1, 0)
            if churn > 0:
                imbalance_ratio = non_churn / churn
            else:
                imbalance_ratio = 0

            # Display imbalance warning
            st.warning(
                f"⚠️ **Imbalance detected in the dataset with a ratio of {imbalance_ratio:.2f}:1.** "
                "To get an accurate prediction, you must fix the imbalance."
            )
            st.write("")

            # Balancing method selection (reduced width)
            col_method, col_spacer = st.columns([0.25, 0.75])
            with col_method:
                balancing_method = st.selectbox(
                    "Select balancing method:",
                    options=["", "Automatic", "SMOTE", "Clustered-Based SMOTE"],
                    key="balancing_method",
                )

            # Display message for Automatic method
            if balancing_method == "Automatic":
                st.info("ℹ️ Data balancing will occur during modelling")

            # Confirm button (below the info message)
            col_button, col_spacer2 = st.columns([0.25, 0.75])
            with col_button:
                if st.button(
                    "Confirm",
                    type="primary",
                    use_container_width=True,
                    key="confirm_balancing",
                ):
                    if balancing_method and balancing_method != "":
                        # Store selected method in session state
                        st.session_state["selected_balancing_method"] = balancing_method
                        st.success(f"✅ Selected: {balancing_method}")
                    else:
                        st.error("❌ Please select a balancing method first")

            st.write("")

            # Create bar chart
            fig = go.Figure()

            fig.add_trace(
                go.Bar(
                    x=churn_counts.index.astype(str),
                    y=churn_counts.values,
                    text=[f"{pct}%" for pct in churn_percentages.values],
                    textposition="outside",
                    marker_color=["#60A5FA", "#F87171"],
                    showlegend=False,
                )
            )

            # Update layout
            fig.update_layout(
                title="Overall Churn Distribution",
                xaxis_title="is_churn",
                yaxis_title="count",
                height=500,
                template="plotly_white",
                margin=dict(l=40, r=40, t=60, b=40),
            )

            # Display the chart
            st.plotly_chart(fig, use_container_width=True)

            # Display statistics
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Total Records", f"{total_count:,}")

            with col2:
                non_churn_pct = churn_percentages.get(0, 0)
                st.metric(
                    "Non-Churned (0)", f"{int(non_churn):,}", delta=f"{non_churn_pct}%"
                )

            with col3:
                churn_pct = churn_percentages.get(1, 0)
                st.metric("Churned (1)", f"{int(churn):,}", delta=f"{churn_pct}%")
        else:
            st.error("❌ 'is_churn' column not found in dataset")
    else:
        st.warning("⚠️ Please load a dataset first")
        st.info("👈 Go to **Step 2: Dataset** to load a dataset")
