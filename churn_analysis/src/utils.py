import json

import numpy as np
import pandas as pd
from scipy import stats


def check_sample_stability(n_total, n_churners, min_n=1000, min_events=50):
    """Check if sample size is sufficient for reliable estimates"""
    return {
        "n_total": int(n_total),
        "n_churners": int(n_churners),
        "n_non_churners": int(n_total - n_churners),
        "is_stable": bool((n_total >= min_n) and (n_churners >= min_events)),  # Convert to bool
        "stability_flags": {
            "sufficient_sample": bool(n_total >= min_n),  # Convert to bool
            "sufficient_events": bool(n_churners >= min_events),  # Convert to bool
        },
    }


def analyze_continuous_feature(df, feature, target="is_churn"):
    """Analyze continuous feature vs binary target"""

    valid = df[[feature, target]].dropna()

    if len(valid) == 0:
        return None

    # Sample stability check
    n_churners = valid[target].sum()
    stability = check_sample_stability(len(valid), n_churners)

    # Descriptive stats
    stats_dict = {
        "mean": float(valid[feature].mean()),
        "median": float(valid[feature].median()),
        "std": float(valid[feature].std()),
        "min": float(valid[feature].min()),
        "max": float(valid[feature].max()),
        "q25": float(valid[feature].quantile(0.25)),
        "q75": float(valid[feature].quantile(0.75)),
        "missing_count": int(df[feature].isnull().sum()),
        "missing_pct": float(df[feature].isnull().mean()),
    }

    # Point-biserial correlation (assumes linear relationship)
    corr_pb, pval_pb = stats.pointbiserialr(valid[target], valid[feature])

    # Spearman correlation (detects monotonic relationships)
    corr_spearman, pval_spearman = stats.spearmanr(valid[target], valid[feature])

    # Means by churn status
    churn_mean = valid[valid[target] == 1][feature].mean()
    no_churn_mean = valid[valid[target] == 0][feature].mean()

    # K-S test (distribution comparison)
    churn_dist = valid[valid[target] == 1][feature]
    no_churn_dist = valid[valid[target] == 0][feature]

    if len(churn_dist) > 0 and len(no_churn_dist) > 0:
        ks_stat, ks_pval = stats.ks_2samp(churn_dist, no_churn_dist)
        t_stat, t_pval = stats.ttest_ind(churn_dist, no_churn_dist)
    else:
        ks_stat, ks_pval = np.nan, np.nan
        t_stat, t_pval = np.nan, np.nan

    return {
        "type": "continuous",
        "n_valid": len(valid),
        "n_total": len(df),
        "sample_stability": stability,
        "descriptive_stats": stats_dict,
        "correlation": {
            "point_biserial_r": float(corr_pb),
            "point_biserial_p": float(pval_pb),
            "spearman_r": float(corr_spearman),
            "spearman_p": float(pval_spearman),
            "strength_linear": (
                "strong"
                if abs(corr_pb) > 0.3
                else "moderate" if abs(corr_pb) > 0.1 else "weak"
            ),
            "strength_monotonic": (
                "strong"
                if abs(corr_spearman) > 0.3
                else "moderate" if abs(corr_spearman) > 0.1 else "weak"
            ),
        },
        "by_churn": {
            "churners_mean": float(churn_mean),
            "non_churners_mean": float(no_churn_mean),
            "difference": float(abs(churn_mean - no_churn_mean)),
        },
        "distribution_tests": {
            "ks_statistic": float(ks_stat) if not np.isnan(ks_stat) else None,
            "ks_p_value": float(ks_pval) if not np.isnan(ks_pval) else None,
            "t_statistic": float(t_stat) if not np.isnan(t_stat) else None,
            "t_p_value": float(t_pval) if not np.isnan(t_pval) else None,
        },
    }


def analyze_categorical_feature(df, feature, target="is_churn"):
    """Analyze categorical feature vs binary target"""

    valid = df[[feature, target]].dropna()

    if len(valid) == 0 or valid[feature].nunique() < 2:
        return None

    # Overall sample stability
    n_churners = valid[target].sum()
    stability = check_sample_stability(len(valid), n_churners)

    # Value counts
    value_counts = df[feature].value_counts()

    # Descriptive stats
    stats_dict = {
        "n_unique": int(df[feature].nunique()),
        "top_categories": {str(k): int(v) for k, v in value_counts.head(10).items()},
        "missing_count": int(df[feature].isnull().sum()),
        "missing_pct": float(df[feature].isnull().mean() * 100),
    }

    # Chi-squared test
    contingency = pd.crosstab(valid[feature], valid[target])
    chi2, pval, dof, expected = stats.chi2_contingency(contingency)

    # Cramér's V
    n = len(valid)
    cramers_v = np.sqrt(chi2 / (n * (min(contingency.shape) - 1)))

    # Churn rate by category + stability check for each category
    churn_by_cat = valid.groupby(feature)[target].agg(["sum", "count", "mean"]).round(4)
    top_categories = churn_by_cat.nlargest(10, "count")

    churn_by_cat_dict = {}
    for cat, row in top_categories.iterrows():
        cat_stability = check_sample_stability(int(row["count"]), int(row["sum"]))
        churn_by_cat_dict[str(cat)] = {
            "churn_rate": float(row["mean"]),
            "count": int(row["count"]),
            "churners": int(row["sum"]),
            "is_stable": cat_stability["is_stable"],
        }

    return {
        "type": "categorical",
        "n_valid": len(valid),
        "n_total": len(df),
        "sample_stability": stability,
        "descriptive_stats": stats_dict,
        "association": {
            "chi_squared": float(chi2),
            "p_value": float(pval),
            "cramers_v": float(cramers_v),
            "strength": (
                "strong"
                if cramers_v > 0.3
                else "moderate" if cramers_v > 0.1 else "weak"
            ),
        },
        "churn_by_category_top10": churn_by_cat_dict,
    }


def analyze_binary_feature(df, feature, target="is_churn"):
    """Analyze binary feature vs binary target"""

    valid = df[[feature, target]].dropna()

    if len(valid) == 0:
        return None

    # Overall sample stability
    n_churners = valid[target].sum()
    stability = check_sample_stability(len(valid), n_churners)

    # Value counts
    value_counts = df[feature].value_counts()

    # Chi-squared test
    contingency = pd.crosstab(valid[feature], valid[target])
    chi2, pval, dof, expected = stats.chi2_contingency(contingency)

    # Phi coefficient
    n = len(valid)
    phi = np.sqrt(chi2 / n)

    # Odds ratio (if 2x2)
    odds_ratio = None
    if contingency.shape == (2, 2):
        a, b = contingency.iloc[0, 1], contingency.iloc[0, 0]
        c, d = contingency.iloc[1, 1], contingency.iloc[1, 0]

        if (b * c) > 0:
            odds_ratio = (a * d) / (b * c)

    # Churn rates by value + stability check for each value
    churn_by_val = valid.groupby(feature)[target].agg(["sum", "count", "mean"])

    churn_by_val_dict = {}
    for idx, row in churn_by_val.iterrows():
        val_stability = check_sample_stability(int(row["count"]), int(row["sum"]))
        churn_by_val_dict[str(int(idx))] = {
            "churn_rate": float(row["mean"]),
            "count": int(row["count"]),
            "churners": int(row["sum"]),
            "is_stable": val_stability["is_stable"],
        }

    return {
        "type": "binary",
        "n_valid": len(valid),
        "n_total": len(df),
        "sample_stability": stability,
        "descriptive_stats": {
            "value_0_count": int(value_counts.get(0, 0)),
            "value_1_count": int(value_counts.get(1, 0)),
            "value_0_pct": float(value_counts.get(0, 0) / len(df) * 100),
            "value_1_pct": float(value_counts.get(1, 0) / len(df) * 100),
            "missing_count": int(df[feature].isnull().sum()),
            "missing_pct": float(df[feature].isnull().mean() * 100),
        },
        "association": {
            "chi_squared": float(chi2),
            "p_value": float(pval),
            "phi_coefficient": float(phi),
            "odds_ratio": float(odds_ratio) if odds_ratio is not None else None,
            "strength": (
                "strong" if phi > 0.3 else "moderate" if phi > 0.1 else "weak"
            ),
        },
        "churn_by_value": churn_by_val_dict,
    }


def print_feature_analysis(feature_name, analysis_results, population):
    """Pretty print analysis results for a single population"""

    if analysis_results is None:
        print(f"  {population}: No valid data")
        return

    ftype = analysis_results["type"]
    n_valid = analysis_results["n_valid"]
    n_total = analysis_results["n_total"]

    # Header
    print(f"\n{population} (N={n_total:,}, Valid={n_valid:,})")
    print("-" * 60)

    # Stability check
    stability = analysis_results.get("sample_stability", {})
    is_stable = stability.get("is_stable", True)
    n_churners = stability.get("n_churners", 0)

    stability_icon = "✓" if is_stable else "⚠"
    print(f"Sample Stability: {stability_icon} {'STABLE' if is_stable else 'UNSTABLE'}")
    print(f"  Total: {n_total:,} | Churners: {n_churners:,}")

    # Feature-type specific output
    if ftype == "continuous":
        print_continuous_analysis(analysis_results)
    elif ftype == "categorical":
        print_categorical_analysis(analysis_results)
    elif ftype == "binary":
        print_binary_analysis(analysis_results)


def print_continuous_analysis(results):
    """Print continuous feature analysis"""

    stats = results["descriptive_stats"]
    corr = results["correlation"]
    by_churn = results["by_churn"]

    # Descriptive stats
    print(f"\nDescriptive Statistics:")
    print(
        f"  Mean: {stats['mean']:.2f} | Median: {stats['median']:.2f} | Std: {stats['std']:.2f}"
    )
    print(f"  Range: [{stats['min']:.2f}, {stats['max']:.2f}]")
    print(f"  Missing: {stats['missing_count']:,} ({stats['missing_pct']:.2%})")

    # Correlation
    print(f"\nCorrelation with Churn:")
    pb_r = corr["point_biserial_r"]
    sp_r = corr["spearman_r"]
    pb_p = corr["point_biserial_p"]
    sp_p = corr["spearman_p"]

    pb_sig = (
        "***" if pb_p < 0.001 else "**" if pb_p < 0.01 else "*" if pb_p < 0.05 else "ns"
    )
    sp_sig = (
        "***" if sp_p < 0.001 else "**" if sp_p < 0.01 else "*" if sp_p < 0.05 else "ns"
    )

    print(f"  Point-biserial r: {pb_r:+.4f} ({pb_sig}) [{corr['strength_linear']}]")
    print(f"  Spearman r:       {sp_r:+.4f} ({sp_sig}) [{corr['strength_monotonic']}]")

    # By churn status
    print(f"\nBy Churn Status:")
    print(f"  Churners:     {by_churn['churners_mean']:.2f}")
    print(f"  Non-churners: {by_churn['non_churners_mean']:.2f}")
    print(f"  Difference:   {by_churn['difference']:.2f}")

    # Distribution tests
    dist = results["distribution_tests"]
    if dist["ks_p_value"] is not None:
        ks_sig = (
            "***"
            if dist["ks_p_value"] < 0.001
            else (
                "**"
                if dist["ks_p_value"] < 0.01
                else "*" if dist["ks_p_value"] < 0.05 else "ns"
            )
        )
        t_sig = (
            "***"
            if dist["t_p_value"] < 0.001
            else (
                "**"
                if dist["t_p_value"] < 0.01
                else "*" if dist["t_p_value"] < 0.05 else "ns"
            )
        )

        print(f"\nDistribution Tests:")
        print(f"  K-S statistic: {dist['ks_statistic']:.4f} ({ks_sig})")
        print(f"  t-statistic:   {dist['t_statistic']:+.4f} ({t_sig})")


def print_categorical_analysis(results):
    """Print categorical feature analysis"""

    stats = results["descriptive_stats"]
    assoc = results["association"]
    by_cat = results["churn_by_category_top10"]

    # Descriptive stats
    print(f"\nDescriptive Statistics:")
    print(f"  Unique values: {stats['n_unique']}")
    print(f"  Missing: {stats['missing_count']:,} ({stats['missing_pct']:.2%})")

    # Association
    chi2 = assoc["chi_squared"]
    pval = assoc["p_value"]
    cramers = assoc["cramers_v"]
    sig = (
        "***" if pval < 0.001 else "**" if pval < 0.01 else "*" if pval < 0.05 else "ns"
    )

    print(f"\nAssociation with Churn:")
    print(f"  Chi-squared: {chi2:.2f} ({sig})")
    print(f"  Cramér's V:  {cramers:.4f} [{assoc['strength']}]")

    # Churn by category
    print(f"\nChurn Rate by Category (Top 10):")
    print(f"  {'Category':<15} {'Churn Rate':>12} {'N':>10} {'Stable':>8}")
    print(f"  {'-'*15} {'-'*12} {'-'*10} {'-'*8}")

    for cat, data in sorted(by_cat.items(), key=lambda x: x[1]["count"], reverse=True):
        stable_icon = "✓" if data["is_stable"] else "⚠"
        cat_display = cat[:15]  # Truncate long category names
        print(
            f"  {cat_display:<15} {data['churn_rate']:>11.2%} {data['count']:>10,} {stable_icon:>8}"
        )


def print_binary_analysis(results):
    """Print binary feature analysis"""

    stats = results["descriptive_stats"]
    assoc = results["association"]
    by_val = results["churn_by_value"]

    # Descriptive stats
    print(f"\nDescriptive Statistics:")
    print(f"  Value 0: {stats['value_0_count']:,} ({stats['value_0_pct']:.2%})")
    print(f"  Value 1: {stats['value_1_count']:,} ({stats['value_1_pct']:.2%})")
    print(f"  Missing: {stats['missing_count']:,} ({stats['missing_pct']:.2%})")

    # Association
    chi2 = assoc["chi_squared"]
    pval = assoc["p_value"]
    phi = assoc["phi_coefficient"]
    odds = assoc["odds_ratio"]
    sig = (
        "***" if pval < 0.001 else "**" if pval < 0.01 else "*" if pval < 0.05 else "ns"
    )

    print(f"\nAssociation with Churn:")
    print(f"  Chi-squared:    {chi2:.2f} ({sig})")
    print(f"  Phi coefficient: {phi:.4f} [{assoc['strength']}]")
    if odds is not None:
        print(f"  Odds ratio:     {odds:.4f}")

    # Churn by value
    print(f"\nChurn Rate by Value:")
    print(f"  {'Value':<8} {'Churn Rate':>12} {'N':>10} {'Stable':>8}")
    print(f"  {'-'*8} {'-'*12} {'-'*10} {'-'*8}")

    for val, data in sorted(by_val.items()):
        stable_icon = "✓" if data["is_stable"] else "⚠"
        print(
            f"  {val:<8} {data['churn_rate']:>11.2%} {data['count']:>10,} {stable_icon:>8}"
        )


def print_population_comparison(feature_name, comparison, feature_type):
    """Print cross-population comparison"""

    if comparison is None:
        return

    print("\n" + "=" * 80)
    print("CROSS-POPULATION COMPARISON")
    print("=" * 80)

    if feature_type == "continuous":
        # K-S tests between populations
        print("\nDistribution Differences (Kolmogorov-Smirnov Test):")
        print(f"  {'Comparison':<30} {'KS Statistic':>15} {'p-value':>12} {'Sig':>6}")
        print(f"  {'-'*30} {'-'*15} {'-'*12} {'-'*6}")

        for pair, results in comparison.items():
            ks_stat = results["ks_statistic"]
            pval = results["p_value"]
            sig = (
                "***"
                if pval < 0.001
                else "**" if pval < 0.01 else "*" if pval < 0.05 else "ns"
            )
            sig_icon = "✓" if results["significant"] else " "

            print(f"  {pair:<30} {ks_stat:>15.4f} {pval:>12.4e} {sig:>4} {sig_icon}")

    elif feature_type in ["categorical", "binary"]:
        # Chi-squared test
        chi2 = comparison["chi_squared"]
        pval = comparison["p_value"]
        sig = (
            "***"
            if pval < 0.001
            else "**" if pval < 0.01 else "*" if pval < 0.05 else "ns"
        )

        print(f"\nFeature Distribution vs Population:")
        print(f"  Chi-squared: {chi2:.2f} ({sig})")
        print(f"  p-value: {pval:.4e}")
        print(
            f"  Interpretation: {'Populations DIFFER significantly' if comparison['significant'] else 'No significant difference'}"
        )


def display_feature_analysis(feature_name, feature_results):
    """Main display function for a feature across all populations"""

    print("\n" + "=" * 80)
    print(f"FEATURE: {feature_name.upper()}")
    print("=" * 80)
    print(f"Type: {feature_results.get('feature_type', 'unknown')}")

    # Display by population
    by_pop = feature_results.get("by_population", {})
    for pop in sorted(by_pop.keys()):
        print_feature_analysis(feature_name, by_pop[pop], pop)

    # Cross-population comparison
    comparison = feature_results.get("population_comparison")
    if comparison:
        print_population_comparison(
            feature_name, comparison, feature_results.get("feature_type")
        )


def compare_populations(df, feature, feature_type):
    """Compare feature distribution across populations"""
    
    populations = sorted(df['population'].unique())
    
    if feature_type == 'continuous':
        # K-S test between all pairs of populations
        results = {}
        for i, pop1 in enumerate(populations):
            for pop2 in populations[i+1:]:
                data1 = df[df['population']==pop1][feature].dropna()
                data2 = df[df['population']==pop2][feature].dropna()
                
                if len(data1) > 0 and len(data2) > 0:
                    ks_stat, ks_pval = stats.ks_2samp(data1, data2)
                    results[f"{pop1}_vs_{pop2}"] = {
                        'ks_statistic': float(ks_stat),
                        'p_value': float(ks_pval),
                        'significant': bool(ks_pval < 0.05)  # Convert to bool
                    }
        return results
    
    elif feature_type in ['categorical', 'binary']:
        # Chi-squared test (population vs feature)
        valid = df[[feature, 'population']].dropna()
        if len(valid) > 0 and valid[feature].nunique() > 1:
            contingency = pd.crosstab(valid['population'], valid[feature])
            chi2, pval, dof, expected = stats.chi2_contingency(contingency)
            return {
                'chi_squared': float(chi2),
                'p_value': float(pval),
                'significant': bool(pval < 0.05)  # Convert to bool
            }
    
    return None


def analyze_all_features(df, features_dict, output_dir, population_col="population"):
    """Run full analysis with live printing"""

    results = {}
    populations = sorted(df[population_col].unique())

    print("\n" + "=" * 80)
    print(f"ANALYZING {len(features_dict)} FEATURES")
    print(f"Populations: {', '.join(populations)}")
    print("=" * 80)

    for feature, ftype in features_dict.items():

        if feature not in df.columns:
            print(f"\n⚠ Skipping {feature} (not in dataframe)")
            continue

        # Run analysis
        feature_results = {
            "feature_name": feature,
            "feature_type": ftype,
            "by_population": {},
        }

        for pop in populations:
            subset = df[df[population_col] == pop]

            if ftype == "continuous":
                pop_results = analyze_continuous_feature(subset, feature)
            elif ftype == "categorical":
                pop_results = analyze_categorical_feature(subset, feature)
            elif ftype == "binary":
                pop_results = analyze_binary_feature(subset, feature)
            else:
                continue

            if pop_results is not None:
                feature_results["by_population"][pop] = pop_results

        feature_results["population_comparison"] = compare_populations(
            df, feature, ftype
        )

        # DISPLAY results immediately
        display_feature_analysis(feature, feature_results)

        # Save to JSON
        results[feature] = feature_results
        output_file = output_dir / f"{feature}_analysis.json"
        with open(output_file, "w") as f:
            json.dump(feature_results, f, indent=2)

    return results
