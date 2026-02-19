# Age Feature: Critical Findings

## The Contamination Problem

**60% of age data is corrupted** — mostly users with `bd=0` (a placeholder for "age not provided"). This contamination created a **false signal** in the raw data that suggested older users churn more. After cleaning, the relationship **completely reversed**: younger users are actually the ones churning.

**Business Impact**: Any model trained on raw `bd` would have misidentified the at-risk segment, targeting retention efforts at the wrong demographic.

---

## The Surprising Truth: Missing Age is Protective

**Users who DON'T provide age churn 11 percentage points LESS than users who do.**

| Population  | Missing Age Churn | Provided Age Churn | Gap |
|-------------|-------------------|---------------------|-----|
| Train_Only  | 37%              | 48%                 | -11pp |
| Val_Only    | 18%              | 29%                 | -11pp |

**Why this matters**: Missing demographics are typically seen as a red flag (incomplete profiles = disengaged users). Here, the opposite is true.

**The story**: Users without age are likely **long-tenure survivors**. When KKBox launched (2004-2015), demographic collection may have been optional. These "incomplete" profiles represent **loyal customers** who've been paying for years.

**Implication**: Don't treat missing age as a data quality problem to fix. It's a **positive signal** of tenure and loyalty.

---

## The Age-Churn Relationship: A Youth Problem

**Younger users churn at 3× the rate of older users.**

**Churn by life stage:**
- Teenagers (10-18): **22% churn** — highest risk
- Young adults (18-25): 13% churn
- Mid-career (26-35): 8% churn  
- Established (46-55): **7% churn** — lowest risk

**The story**: Teenagers and young adults are experimenting with the service. They have:
- Less disposable income (price-sensitive)
- More alternatives (Spotify, YouTube Music)
- Less commitment to music libraries
- Higher life volatility (moving, school, job changes)

**Mid-career and older users** have stable income, established music preferences, and lower churn inertia.

**Business Opportunity**: 
- **Retention**: Target 10-25 age group with student discounts, family plans, or engagement campaigns
- **Acquisition**: Focus growth on 26-45 segment (lower CAC due to better retention)

---

## Why the Original Analysis Was Wrong

**Before cleaning**: Higher `bd` values correlated with more churn → "Older users are at risk"

**After cleaning**: Higher age correlated with LESS churn → "Younger users are at risk"

**What happened**: The `bd=0` sentinel contaminated the churn rate. When you treat 0 as a numeric value:
- Churners had higher average `bd` (more likely to provide age)
- Non-churners had lower average `bd` (more likely to have `bd=0`, which are survivors)

This created a **spurious positive correlation** that disappeared once zeros were removed.

**Lesson**: Sentinel values in numeric features can completely invert relationships. Always clean before analyzing.

---

## Feature Engineering Decisions

### ✅ KEEP
1. **`age_missing`** (binary: 1 if age unknown, 0 otherwise)
   - Strong protective signal
   - Captures long-tenure survivors

2. **`age_group`** (categorical: 10-18, 18-25, 26-35, 36-45, 46-55, 55+)
   - Captures non-linear relationship
   - 3× churn range across groups
   - Interpretable for business (life stages)

### ⚠️ OPTIONAL
3. **`bd_cleaned`** (continuous age with outliers removed)
   - Weak signal, but may help tree-based models
   - Redundant if using `age_group`

### ❌ DROP
4. **Original `bd`** (raw birth date field)
   - 60% corrupted
   - Inverted relationship
   - Will introduce bias

---

## Model Implications

**For targeting**: Focus retention campaigns on 10-25 age group (3× higher risk than 46-55)

**For segmentation**: Don't penalize missing demographics — they represent your most loyal cohort

**For feature importance**: Age is a **moderate predictor** in Val_Only, **weak** in Train_Only. Population heterogeneity means you may need population-specific models or interaction terms.
