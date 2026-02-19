# Gender Feature: Critical Findings

## The Non-Difference: Male vs Female

**Gender has virtually zero predictive power.**

The churn rate difference between male and female users is **less than 1.2 percentage points** across all populations:

| Population  | Male Churn | Female Churn | Difference | Statistical Significance |
|-------------|------------|--------------|------------|-------------------------|
| Shared      | 1.67%      | 1.68%        | 0.01pp     | ✗ Not significant (p=0.89) |
| Train_Only  | 48.55%     | 47.38%       | 1.18pp     | ✓ Significant but TRIVIAL |
| Val_Only    | 29.50%     | 28.50%       | 1.00pp     | ✗ Not significant (p=0.06) |

**Why this matters**: Even in Train_Only where the difference is statistically significant, the **business impact is negligible**. A 1.18pp difference means if you had 10,000 male and 10,000 female users, you'd see 118 more male churners. That's not enough to justify separate retention strategies.

**Implication**: Gender (male/female) provides no actionable insight. Any retention campaign targeting "males" vs "females" would be wasting segmentation effort.

**Statistical paradox**: Train_Only shows "significance" (p=0.004) purely due to large sample size (59k users). This is a textbook example of **statistical significance without business relevance**.

---

## The Real Signal: Missing Gender is Protective

**Users who DON'T provide gender churn 11 percentage points LESS than users who do.**

| Population  | Missing Gender | Provided Gender | Gap    | Effect Strength |
|-------------|----------------|-----------------|--------|-----------------|
| Shared      | 1.00% churn    | 1.67% churn     | -0.67pp | Weak (V=0.029)  |
| Train_Only  | 37.15% churn   | 48.00% churn    | -10.84pp | Strong (V=0.110) |
| Val_Only    | 17.80% churn   | 29.03% churn    | -11.23pp | Strong (V=0.133) |

**The same survivor bias as age**: Missing gender = long-tenure users from earlier cohorts when demographic collection was optional or less enforced.

**The story**: When you see a user profile without gender, you're likely looking at someone who:
- Signed up years ago (2004-2015 era)
- Has been paying continuously (survived multiple churn windows)
- Represents established, loyal customer base

**Business Opportunity**: Missing demographics should be treated as a **positive loyalty signal**, not a data quality problem. These are your most stable customers.

---

## Data Quality: 60% Missing

**60% of users have no gender recorded** (631,240 out of 1,051,727 total records):

| Population  | No Gender | Sample Size | Missing % |
|-------------|-----------|-------------|-----------|
| Full Dataset| 631k      | 1,052k      | **60.02%** |
| Shared      | 433k      | 869k        | 50%       |
| Train_Only  | 52k       | 122k        | 47%       |
| Val_Only    | 27k       | 61k         | 48%       |

Unlike age (where `bd=0` was a sentinel), gender appears to be genuinely missing—users never provided it or it wasn't collected during registration.

**Why it's not a problem**: The missingness itself is the signal. We don't need to impute or fix it.

---

## Association Strength: Moderate (But Misleading)

Statistical tests show **moderate association** in newer populations (Cramér's V = 0.11-0.13), but this is **entirely driven by the missingness indicator**, not by male vs female differences.

**Decomposition of signal:**
- **~99% of signal**: Missing vs Provided (11pp gap in Train_Only/Val_Only)
- **~1% of signal**: Male vs Female (1pp gap)

**Evidence from isolated comparison**: When testing male vs female alone (excluding missing):
- Shared: χ²=0.02, **p=0.89** (not significant)
- Train_Only: χ²=8.14, p=0.004 (significant, but effect size <2pp)
- Val_Only: χ²=3.48, **p=0.06** (not significant)

**What this means**: The overall Cramér's V statistic (0.11-0.13) is picking up the strong missing/provided split, but masking the fact that within the "provided" group, gender is useless.

**Lesson**: Don't confuse statistical significance with business relevance. A feature can have p<0.001 and still provide zero actionable insight.

---

## Feature Engineering Decisions

### ✅ KEEP
1. **`gender_missing`** (binary: 1 if gender unknown, 0 otherwise)
   - Strong protective signal in Train_Only/Val_Only (11pp churn reduction, V=0.11-0.13)
   - Weak but significant in Shared (0.67pp churn reduction, V=0.029)
   - Captures long-tenure survivors
   - Same interpretation as `age_missing`

### ❌ DROP
2. **Original `gender`** (categorical: male/female/nan)
   - Male vs Female: <1.2pp difference (no business value)
   - Not statistically significant in 2 out of 3 populations
   - Where significant (Train_Only), effect size is trivial (1.18pp)
   - All signal captured by missingness indicator
   - Adds noise without information

**Final verdict**: Gender as a demographic category (male/female) has **zero predictive or business value**. The only useful transformation is the missingness indicator.

---

## Model Implications

**For targeting**: Gender-based segmentation (male vs female) will NOT improve campaign performance. Focus on missingness as a loyalty proxy instead.

**For feature importance**: If a model shows high importance for `gender`, it's because of the missing/provided split, not because males and females behave differently. Use `gender_missing` explicitly to make this clear.

**For fairness**: Since gender has no predictive power, there's no risk of gender-based discrimination in model predictions. Models will treat males and females identically (after removing the missingness effect).

---

## Comparison to Age

Both age and gender exhibit the **same survivor bias pattern**:

| Feature | Missing = Protective | Provided Variable Signal |
|---------|---------------------|--------------------------|
| Age     | ✓ Yes (-11pp)       | Moderate (3× churn range across age groups) |
| Gender  | ✓ Yes (-12pp)       | None (<1pp male vs female) |

**Key difference**: After accounting for missingness, age still provides signal (younger → higher churn), but gender provides nothing (male ≈ female).

**Decision**: Keep both missingness indicators, but only keep age for further modeling.

