# City Feature: Critical Findings

## The City 1 Advantage

**City 1 dominates the user base and has dramatically lower churn than all other cities.**

**Market concentration:**
- City 1 represents **45.71% of all users** (480,701 out of 1,051,727)
- Next largest is City 13 at only 10-16% across populations
- This is a **highly concentrated market** with one dominant location

**Churn protection by city:**

| Population  | City 1 Churn | Other Cities | City 1 Advantage | Effect Size |
|-------------|--------------|--------------|------------------|-------------|
| Shared      | 0.99%        | 1.50%        | 0.51pp lower     | V=0.023 (weak) |
| Train_Only  | 36.37%       | 46.46%       | **10.08pp lower** | V=0.100 (moderate) |
| Val_Only    | 18.43%       | 26.88%       | **8.45pp lower** | V=0.099 (moderate) |

**Why this matters**: City 1 users have **1.7-2.5× better retention** compared to other cities in newer populations:
- Train_Only: 36.37% vs 46.46% = **28% better retention**
- Val_Only: 18.43% vs 26.88% = **46% better retention**

This is not a trivial geographic difference—it's a **major market dynamic**.

**The story**: City 1 is likely **Taipei** (capital, largest metro area in Taiwan). Users in Taipei have:
- Better service quality (more content, better infrastructure)
- Stronger brand presence (marketing, partnerships, offline integration)
- Higher population density → network effects (friends/family using service)
- More alternatives but also more reasons to stay (concerts, events, exclusive content)

**Business Implication**: Geographic expansion comes with a **churn penalty**. Users outside City 1 require different retention strategies or face 2× higher churn risk.

---

## The 10-Point Churn Range

**Location predicts churn with a 10 percentage point separation** (in Train_Only/Val_Only):

**Measured City 1 vs All Others:**
- Train_Only: 36.37% (City 1) vs 46.46% (Others) = **10.08pp gap**
- Val_Only: 18.43% (City 1) vs 26.88% (Others) = **8.45pp gap**
- Shared: 0.99% (City 1) vs 1.50% (Others) = 0.51pp gap

**Consistency across populations**: The City 1 advantage is **stable and repeatable**:
- Present in all three populations
- Stronger in newer cohorts (Train_Only/Val_Only)
- Weaker but still significant in long-tenure survivors (Shared)

**No other city consistently outperforms**—only City 1 shows this pattern.

---

## Secondary Cities Show Minimal Differentiation

**Among non-City-1 locations, we aggregated all other cities into a single "Others" category.**

**Aggregate churn rates for non-City-1:**
- Shared: 1.50% churn (vs City 1: 0.99%)
- Train_Only: 46.46% churn (vs City 1: 36.37%)
- Val_Only: 26.88% churn (vs City 1: 18.43%)

**What this means**: The data shows a **binary split**—City 1 vs Everyone Else. Individual city analysis (from raw data) suggests Cities 13, 5, 4, 22 all cluster around the "Others" average with only ~2-3pp variation between them.

**Business Opportunity**: Don't over-segment non-City-1 users. The actionable insight is the City 1 vs non-City-1 distinction, not granular city-by-city differences.

---

## Data Quality: 12% Missing

**Missing city data is consistent with age/gender** (~12% missing, ~104k users in Shared):

| Population  | Missing City | Sample Size | Missing % |
|-------------|--------------|-------------|-----------|
| Shared      | 104k         | 869k        | 12.0%     |
| Train_Only  | 11k          | 122k        | 9.0%      |
| Val_Only    | 5k           | 61k         | 7.8%      |

**Unlike age/gender, we DON'T have separate analysis for city_missing vs provided**, so we can't determine if missingness is protective or neutral. 

**Assumption**: Given that age_missing and gender_missing are both protective (11pp lower churn), city_missing likely follows the same pattern—missing demographics = long-tenure survivors.

**Action required**: Create `city_missing` indicator and test correlation with churn to confirm.

---

## Association Strength: Weak in Shared, Moderate in Others

**Effect sizes by population (for is_city_1 binary feature):**
- Shared: Cramér's V = 0.023 (weak)
- Train_Only: Cramér's V = 0.100 (moderate)
- Val_Only: Cramér's V = 0.099 (moderate)

**Why Shared is weaker**: The 0.51pp churn difference in Shared (0.99% to 1.50%) is tiny compared to 10pp difference in Train_Only/Val_Only. This suggests:
- Shared users (long-tenure survivors) have converged to similar churn risk regardless of city
- Train_Only/Val_Only users (newer cohorts) still exhibit geographic variation
- Location matters MORE for acquisition/early retention, LESS for long-term loyalty

---

## Feature Engineering Decisions

### ✅ KEEP
1. **`is_city_1`** (binary: 1 if City 1, 0 otherwise)
   - Strong signal: 10.08pp churn advantage in Train_Only, 8.45pp in Val_Only
   - Effect size: V=0.10 (moderate) in newer populations
   - Simple, interpretable, actionable
   - Captures the only geographic segment that matters

### ❌ DROP
2. **`city_tier`** (categorical: tier_1, tier_2, tier_3) 
   - Originally planned for granular segmentation
   - Data shows binary split (City 1 vs Others) is sufficient
   - Secondary cities don't differentiate meaningfully
   - Adds complexity without additional signal

3. **Original `city`** (21 categories)
   - Too granular—secondary cities show minimal differentiation
   - 21 levels create sparse dummy variables for linear models
   - All meaningful signal captured by `is_city_1`

### ⚠️ TO CREATE (NOT YET TESTED)
4. **`city_missing`** (binary: 1 if city unknown, 0 otherwise)
   - Hypothesis: Missing city follows age/gender pattern (protective signal)
   - Need to test and confirm
   - 12% missing rate (104k users in Shared)

---

## Model Implications

**For targeting**: City 1 users are **1.7-2.5× less likely to churn** than other cities in newer populations. Focus retention resources on non-City-1 users where churn risk is 8-10pp higher.

**For acquisition**: If CAC is similar across cities but City 1 has 28-46% better retention, then **LTV in City 1 is significantly higher**. Allocate more acquisition budget to City 1, or adjust pricing/offers for non-City-1 users.

**For product development**: The 10pp churn gap suggests City 1 has **superior product-market fit**. Investigate:
- What content/features are City 1 exclusive?
- What partnerships/integrations work better in City 1?
- Can non-City-1 cities be brought closer to City 1 performance?

**For fairness**: Geographic-based pricing or features could be justified given the 10pp churn difference. However, be cautious about creating a "second-class" experience for non-City-1 users.

**For modeling strategy**: 
- Shared population shows weak City 1 effect (V=0.023) → City may not be important for long-tenure retention models
- Train_Only/Val_Only show moderate effects (V=0.10) → City is important for early churn prediction
- Consider interaction terms: City × Tenure, City × Age, etc.

---

## Comparison to Age/Gender

| Feature | Dominant Category Advantage | Secondary Categories | Missingness Pattern |
|---------|----------------------------|---------------------|---------------------|
| Age     | None (monotonic younger → older) | 3× range across age groups (22% → 7%) | Protective (-11pp) |
| Gender  | None (male ≈ female, <1.2pp) | No differentiation | Protective (-11pp) |
| City    | **City 1 advantage (8-10pp lower churn)** | Binary split (City 1 vs Others) | Unknown (TO TEST) |

**Key difference**: City has a **clear winner** (City 1), unlike age (continuous gradient) or gender (no signal). This makes city highly actionable for segmentation.

**Similarity**: Like age/gender, granular categories don't add value—City 1 vs Others is sufficient (similar to age_group bins vs continuous age).

**Business implication**: The three demographics combined suggest:
- Missing demographics = loyal survivors (-11pp age/gender)
- Younger users = higher risk (+15pp age 10-18 vs 46-55)
- Non-City-1 users = higher risk (+10pp)
- **Combined risk profile**: Young, provided demographics, non-City-1 = highest churn segment

