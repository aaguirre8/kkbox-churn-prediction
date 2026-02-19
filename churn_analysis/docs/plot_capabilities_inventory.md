# Plot Capabilities Inventory

This document provides a comprehensive inventory of all visualization capabilities available in the `src` directory.

## Overview

The codebase contains **7 visualization modules** with **20+ distinct plot types**, all built on **Plotly** for interactive visualizations. Most modules include both standalone plotting functions and interactive Jupyter widget wrappers.

---

## 1. Percentile Risk Curve (`percentile_risk_curve.py`)

### Core Function
- **`plot_percentile_risk_curve()`**
  - **Purpose**: Shows cumulative churn rate up to each percentile of a continuous feature
  - **Visualization**: Line chart with optional confidence bands
  - **X-axis**: Percentile (0-100%)
  - **Y-axis**: Cumulative churn rate (%)
  - **Features**:
    - Multi-population overlay (Shared, Train_Only, Val_Only)
    - Confidence intervals (Wilson score method)
    - Outlier clipping
    - Customizable percentile steps
  - **Use Case**: Identify risk thresholds (e.g., "Top 20% of users by price have 50% churn")

### Interactive Wrapper
- **`create_interactive_percentile_curve()`**
  - Jupyter widget interface
  - Controls: Feature dropdown, percentile step, outlier bounds, confidence settings, population checkboxes

---

## 2. Metric vs Churn Plot (`metric_vs_churn_plot.py`)

### Core Function
- **`plot_metric_vs_churn_multi_population()`**
  - **Purpose**: Dual-axis chart showing distribution and churn rate across binned continuous values
  - **Visualization**: Histogram (user count) + Line chart (churn rate per bin)
  - **X-axis**: Binned feature values
  - **Y-axis (left)**: User count
  - **Y-axis (right)**: Churn rate (%)
  - **Features**:
    - Multi-population comparison
    - Sample size stability indicators (circle = stable, X = small sample)
    - Outlier clipping
    - Customizable binning
  - **Use Case**: Understand how churn rate varies across feature ranges

### Interactive Wrapper
- **`create_interactive_metric_explorer()`**
  - Controls: Feature selection, bin count, outlier bounds, minimum sample size, population selection

---

## 3. Risk Band Heatmap (`risk_band_heatmap.py`)

### Core Function
- **`plot_risk_band_heatmap()`**
  - **Purpose**: Heatmap showing churn rate intensity across feature bins and populations
  - **Visualization**: 2D heatmap
  - **X-axis**: Binned continuous feature ranges
  - **Y-axis**: Population segments
  - **Color intensity**: Churn rate (%)
  - **Features**:
    - Annotations show churn rate % and sample size
    - Warning indicators for small samples
    - Customizable colorscale
    - Outlier clipping
  - **Use Case**: Quick visual identification of high-risk segments

### Interactive Wrapper
- **`create_interactive_risk_heatmap()`**
  - Controls: Feature selection, bin count, outlier bounds, colorscale selection, population selection

---

## 4. Sankey Diagrams (`sankey_plots_utils.py`)

### Functions

#### 4.1 **`plot_churn_transition_sankey()`**
- **Purpose**: Shows state transitions between two time points
- **Flow**: Status (Time 1) → Status (Time 2)
- **Nodes**: Active/Churned at T1 and T2
- **Use Case**: Analyze churn recovery, reactivation patterns

#### 4.2 **`plot_population_churn_sankey()`**
- **Purpose**: Shows flow from population segments to churn outcomes
- **Flow**: Population → Churn Status
- **Use Case**: Compare churn rates across populations visually

#### 4.3 **`plot_demographic_funnel_sankey()`**
- **Purpose**: Multi-stage funnel through demographic features
- **Flow**: Feature 1 → Feature 2 → ... → Churn Status
- **Features**:
  - Limits categories per feature (top N)
  - Color-coded by stage
- **Use Case**: Identify demographic pathways to churn

#### 4.4 **`plot_cohort_lifecycle_sankey()`**
- **Purpose**: Shows cohort flow through tenure stages to churn
- **Flow**: Registration Cohort → Tenure Group → Churn Status
- **Features**:
  - Limits to top cohorts/tenure groups
  - Color-coded by lifecycle stage
- **Use Case**: Understand how different cohorts age and churn

---

## 5. Cohort Analysis (`cohort_plot_utils.py`)

### Functions

#### 5.1 **`plot_multi_population_retention_curves()`**
- **Purpose**: Side-by-side retention curves faceted by population
- **Visualization**: Line charts (one subplot per population)
- **X-axis**: Time since cohort start
- **Y-axis**: Retention rate (%)
- **Features**:
  - Multiple cohorts per population
  - Color-coded by cohort
  - Shared legend
- **Use Case**: Compare retention patterns across populations

#### 5.2 **`plot_cohort_heatmap()`**
- **Purpose**: Classic cohort retention/churn table
- **Visualization**: 2D heatmap
- **X-axis**: Time periods
- **Y-axis**: Cohorts
- **Color**: Retention or churn rate (%)
- **Features**:
  - Optional population filtering
  - Custom cohort/time ordering
  - Minimum sample size threshold
- **Use Case**: Standard cohort analysis visualization

#### 5.3 **`plot_multi_population_cohort_delta()`**
- **Purpose**: 3-panel comparison showing baseline, comparison, and differential
- **Visualization**: Three side-by-side heatmaps
- **Panels**:
  1. Baseline population retention
  2. Comparison population retention
  3. Differential (difference in percentage points)
- **Use Case**: Compare cohort performance between populations

---

## 6. Cross-Segmentation Analysis (`cross_segment_plot_utils.py`)

### Functions

#### 6.1 **`plot_multi_population_heatmaps()`**
- **Purpose**: Side-by-side heatmaps for cross-segmentation analysis
- **Visualization**: Multiple 2D heatmaps (one per population)
- **X-axis**: Category 2
- **Y-axis**: Category 1
- **Color**: Churn rate, count, or churn count
- **Features**:
  - Shared colorscale range for comparison
  - Annotations with churn rate and sample size
  - Warning indicators for small samples
- **Use Case**: Compare churn rates across categorical combinations

#### 6.2 **`plot_population_bubble_matrix()`**
- **Purpose**: 4-dimensional visualization combining two categories
- **Visualization**: Scatter plot with bubbles
- **X-axis**: Category 1
- **Y-axis**: Category 2
- **Bubble size**: User count
- **Bubble color**: Churn rate
- **Multiple bubbles**: One per population (offset to avoid overlap)
- **Use Case**: Identify high-risk segments across multiple dimensions

#### 6.3 **`plot_risk_differential_heatmap()`**
- **Purpose**: Shows difference in churn rates between two populations
- **Visualization**: 2D heatmap
- **X-axis**: Category 2
- **Y-axis**: Category 1
- **Color**: Difference in percentage points (centered at 0)
- **Features**:
  - Annotations show both populations' rates and sample sizes
  - Red = worse, Green = better/similar
- **Use Case**: Identify segments where one population is significantly more at risk

#### 6.4 **`plot_sankey_flow_diagram()`**
- **Purpose**: Multi-stage flow through categories to churn
- **Flow**: Population → Category 1 → Category 2 → Churn Outcome
- **Features**:
  - Color-coded by population and outcome
  - Minimum flow size threshold
- **Use Case**: Understand user journey through demographic segments

### Interactive Wrapper
- **`create_cross_segment_explorer()`**
  - Unified interface for all 4 cross-segmentation visualizations
  - Controls: Visualization type, category selection, sample size threshold

---

## 7. Utility Functions (`utils.py`)

### Analysis Functions (Non-Plotting)
- **`analyze_continuous_feature()`**: Statistical analysis of continuous features
- **`analyze_categorical_feature()`**: Statistical analysis of categorical features
- **`analyze_binary_feature()`**: Statistical analysis of binary features
- **`compare_populations()`**: Cross-population statistical comparisons
- **`check_sample_stability()`**: Sample size validation

### Display Functions
- **`print_feature_analysis()`**: Pretty-print analysis results
- **`display_feature_analysis()`**: Main display function for feature analysis

**Note**: These are analysis utilities, not plotting functions, but support the visualization workflow.

---

## Common Features Across All Plots

### Standard Capabilities
- **Multi-population support**: Most plots support Shared, Train_Only, Val_Only populations
- **Interactive**: All plots use Plotly for zoom, pan, hover tooltips
- **Customizable**: Title, figure size, colors, thresholds
- **Data quality**: Outlier clipping, minimum sample size checks, missing data handling
- **Population colors**: Consistent color scheme (Blue=Shared, Red=Train_Only, Green=Val_Only)

### Interactive Widget Features
- Feature selection dropdowns
- Parameter sliders (bins, thresholds, percentiles)
- Population checkboxes
- Show/hide toggles
- Update buttons

---

## Visualization Categories

### By Analysis Type

1. **Continuous Feature Analysis**
   - Percentile Risk Curve
   - Metric vs Churn Plot
   - Risk Band Heatmap

2. **Categorical/Cross-Segmentation Analysis**
   - Multi-Population Heatmaps
   - Population Bubble Matrix
   - Risk Differential Heatmap
   - Sankey Flow Diagram

3. **Temporal/Cohort Analysis**
   - Retention Curves
   - Cohort Heatmaps
   - Cohort Delta Comparison
   - Churn Transition Sankey
   - Cohort Lifecycle Sankey

4. **Flow/Transition Analysis**
   - All Sankey diagrams
   - Demographic Funnel
   - Population Churn Flow

### By Use Case

- **Risk Identification**: Percentile curves, risk heatmaps, bubble matrices
- **Population Comparison**: Multi-population plots, differential heatmaps
- **Temporal Patterns**: Cohort heatmaps, retention curves, transition diagrams
- **Segmentation**: Cross-segmentation heatmaps, Sankey flows
- **Exploratory Analysis**: Interactive widgets for all plot types

---

## Summary Statistics

- **Total Plot Functions**: 20+
- **Interactive Widgets**: 5
- **Sankey Diagrams**: 5
- **Heatmaps**: 6
- **Line/Scatter Charts**: 4
- **Cohort Visualizations**: 3
- **Cross-Segmentation Visualizations**: 4

All visualizations are production-ready, include error handling, and support multi-population analysis for comprehensive churn investigation.

