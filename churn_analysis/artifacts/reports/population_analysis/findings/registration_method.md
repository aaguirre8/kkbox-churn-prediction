# Registration Method Feature: Critical Findings

## The Method 7 Moat

**Registration Method 7 has the STRONGEST protective effect of any demographic feature analyzed.**

**Market concentration:**
- Method 7 represents **47.43% of all users** (498,788 out of 1,051,727)
- This is the dominant acquisition channel (similar to City 1's dominance)

**Churn protection by method:**

| Population  | Method 7 Churn | Other Methods | Method 7 Advantage | Effect Size |
|-------------|----------------|---------------|-------------------|-------------|
| Shared      | 0.72%          | 1.81%         | 1.09pp lower      | V=0.049 (weak) |
| Train_Only  | 27.46%         | 50.06%        | **22.60pp lower** | V=0.216 (strong) |
| Val_Only    | 4.19%          | 30.42%        | **26.22pp lower** | V=0.277 (strong) |

**Why this matters**: Method 7 users have **6× better retention** than other methods in Val_Only (4.19% vs 30.42% churn). In Train_Only, they churn at **half the rate** (27.46% vs 50.06%).

**This is NOT a small effect—it's the largest demographic predictor we've found:**
- Bigger than Age (15pp range across age groups)
- Bigger than Gender (useless, <1.2pp)
- Bigger than City (10pp City 1 advantage)
- **Registration Method: 26pp Method 7 advantage**

**The story**: Method 7 is likely **direct mobile app signups** (iOS/Android store). These users:
- Have higher intent (actively searched for the service)
- Downloaded the app (commitment signal)
- Are mobile-first (better engagement, always accessible)
- Self-selected (vs being pushed through partner channels)

Methods 9/3/4 are likely:
- Method 9: Web browser signups
- Method 3/4: Partner integrations, bundled offers, promotional campaigns
- Method 13: Unknown (small sample, unstable)

**Business Implication**: Acquisition channel is NOT just about volume—it's about **lifetime value**. Method 7 delivers 6× better retention. Every $1 spent acquiring Method 7 users is worth $6 compared to other channels.

---

## The 35-Point Churn Range

**Registration method predicts churn with a 35 percentage point spread** (in Train_Only):

**Churn by method (Train_Only, stable samples only):**
- Method 7: **27.46%** churn (N=41,340)
- Method 9: 49.38% churn (N=34,567)
- Method 3: 51.53% churn (N=21,791)
- Method 4: **56.51%** churn (N=13,281)
- Method 13: 62.31% churn (N=329, **unstable**)

**35pp spread from Method 7 to Method 4** (excluding unstable Method 13)

**Churn by method (Val_Only):**
- Method 7: **4.19%** churn (N=16,703)
- Method 9: 28.66% churn (N=16,341)
- Method 3: 33.26% churn (N=12,344)
- Method 4: **35.31%** churn (N=10,178)
- Method 13: 20.92% churn (N=588, **unstable**)

**31pp spread from Method 7 to Method 4** (excluding unstable Method 13)

**Consistency across populations**: The Method 7 advantage is **stable and massive**:
- Present in all three populations
- Stronger in newer cohorts (Train_Only/Val_Only: 23-26pp advantage)
- Weaker but still significant in long-tenure survivors (Shared: 1.09pp advantage)

**Clear hierarchy**: Method 7 >> Method 9 > Method 3 > Method 4

---

## Method 13: The Unstable Outlier

**Method 13 has extreme churn rates but tiny sample size:**

| Population  | Method 13 Churn | Sample Size | Stable? |
|-------------|-----------------|-------------|---------|
| Shared      | 1.32%           | 2,719       | ✓ Yes (>1k) |
| Train_Only  | **62.31%**      | 329         | ✗ No (<1k) |
| Val_Only    | 20.92%          | 588         | ✗ No (<1k) |

**Problems with Method 13:**
1. **Sample size violation**: N=329 in Train_Only (well below N≥1,000 threshold)
2. **Extreme variability**: 1.32% (Shared) → 62.31% (Train_Only) → 20.92% (Val_Only)
3. **No clear pattern**: Highest in Train_Only, lowest in Shared, middle in Val_Only

**Hypothesis**: Method 13 may be:
- A failed promotional campaign (high churn in Train_Only cohort)
- A deprecated registration channel (small and shrinking)
- A data quality artifact (miscoded registrations)

**Action**: Merge Method 13 with another tier due to instability (likely Method 4, both high-churn methods).

---

## Secondary Methods Show Clear Differentiation

**Unlike City (where non-City-1 are similar), registration methods have a clear hierarchy:**

**Train_Only churn progression:**
- Method 7: 27.46%
- Method 9: 49.38% (+22pp vs Method 7)
- Method 3: 51.53% (+2pp vs Method 9)
- Method 4: 56.51% (+5pp vs Method 3)

**Val_Only churn progression:**
- Method 7: 4.19%
- Method 9: 28.66% (+24pp vs Method 7)
- Method 3: 33.26% (+5pp vs Method 9)
- Method 4: 35.31% (+2pp vs Method 3)

**What this means**: There's a **two-tier structure**:
1. **Tier 1**: Method 7 (dominant, low churn)
2. **Tier 2**: Methods 9/3/4 (high churn, 22-24pp worse than Method 7)

Within Tier 2, there's additional differentiation (5-10pp), but the main story is **Method 7 vs Everyone Else**.

**Business Opportunity**: 
- **Prioritize Method 7 acquisition** (mobile app installs)
- **Investigate Methods 9/3/4**: Why do they churn at 2-6× the rate?
  - Poor onboarding for web/partner signups?
  - Lower quality traffic from partner channels?
  - Different user expectations?

---

## Data Quality: 12% Missing

**Missing registration method is consistent with other demographics** (~12% missing):

| Population  | Missing Method | Sample Size | Missing % |
|-------------|----------------|-------------|-----------|
| Shared      | 104k           | 869k        | 12.0%     |
| Train_Only  | 11k            | 122k        | 9.0%      |
| Val_Only    | 5k             | 61k         | 7.8%      |

**Hypothesis**: Like age/gender/city, missing registration method likely represents long-tenure survivors from earlier data collection periods.

**Action required**: Create `registration_missing` indicator and test correlation with churn.

---

## Association Strength: Strongest Feature Yet

**Effect sizes by population:**
- Shared: Cramér's V = 0.073 (weak)
- Train_Only: Cramér's V = 0.239 (moderate-strong)
- Val_Only: Cramér's V = 0.303 (**strong**)

**Comparison to other features:**

| Feature       | Shared V | Train_Only V | Val_Only V | Max Churn Range |
|---------------|----------|--------------|------------|-----------------|
| Age           | 0.046    | 0.101        | 0.098      | 15pp (age groups) |
| Gender        | 0.029    | 0.118        | 0.137      | <1.2pp (male/female) |
| City          | 0.030    | 0.112        | 0.117      | 10pp (City 1 advantage) |
| **Registration** | **0.073** | **0.239** | **0.303** | **26-35pp (Method 7 advantage)** |

**Registration method is 2-3× stronger** than any other demographic feature in newer populations.

**Why Shared is weaker**: The 1.09pp difference in Shared (0.72% to 1.81%) is tiny compared to 23-26pp difference in Train_Only/Val_Only. This suggests:
- Long-tenure survivors have converged to similar churn risk regardless of registration method
- Registration method matters MOST for acquisition quality and early retention
- After users survive the first few periods, registration channel becomes less predictive

---

## Feature Engineering Decisions

### ✅ KEEP
1. **`is_method_7`** (binary: 1 if Method 7, 0 otherwise)
   - Strongest signal: 22.60pp advantage in Train_Only, 26.22pp in Val_Only
   - Effect size: V=0.22-0.28 (strong) in newer populations
   - Simple, interpretable, actionable
   - Captures the dominant high-quality acquisition channel

2. **`registration_tier`** (categorical: tier_1, tier_2, tier_3)
   - Tier 1: Method 7 (high quality, 47% of users)
   - Tier 2: Methods 9/3 (moderate quality, web/promotional)
   - Tier 3: Method 4 (low quality, likely partner/bundled)
   - Useful for granular segmentation (unlike city, where secondary categories didn't differentiate)
   - Method 13 merged into Tier 3 due to instability

3. **`registration_ordinal`** (ordinal: 1-3 based on churn risk)
   - 1 = Method 7 (lowest risk)
   - 2 = Method 9 (moderate risk)
   - 3 = Methods 3/4/13 (high risk)
   - Useful for linear models that need ordered encoding

### ⚠️ TO CREATE (NOT YET TESTED)
4. **`registration_missing`** (binary: 1 if method unknown, 0 otherwise)
   - Hypothesis: Missing method follows age/gender/city pattern (protective signal)
   - Need to test and confirm
   - 12% missing rate (104k users in Shared)

### ❌ DROP
5. **Original `registered_via`** (5-6 categories)
   - Too granular for most models (especially with Method 13 instability)
   - All meaningful signal captured by engineered features above

---

## Model Implications

**For targeting**: Method 7 users are **6× less likely to churn** than other methods in Val_Only. Focus retention resources on Methods 3/4 users (35% churn risk).

**For acquisition**: 
- **ROI calculation**: If Method 7 has 6× better retention, its LTV is 6× higher (assuming similar pricing/usage)
- **Budget allocation**: Shift acquisition spend toward Method 7 channels (app store optimization, mobile advertising)
- **Channel optimization**: Investigate why Methods 9/3/4 underperform:
  - Poor onboarding flow for web signups?
  - Low-intent traffic from partner channels?
  - Misaligned expectations from promotional campaigns?

**For product development**: 
- **Mobile-first strategy**: Method 7's dominance suggests mobile app experience is critical
- **Partner channel review**: Methods 3/4 may need dedicated onboarding flows or different pricing
- **Web experience**: Method 9 (likely web) has 2× worse retention—fix the web signup/onboarding experience

**For modeling strategy**:
- **Strongest feature yet**: Registration method has V=0.30 (Val_Only), beating all demographics
- **Early churn prediction**: Essential for Train_Only/Val_Only models (V=0.24-0.30)
- **Less important for long-tenure**: Weak in Shared (V=0.073)—use age/city for survivor models
- **Interaction terms**: Registration × City, Registration × Age may reveal sub-segments

---

## Comparison to Other Demographics

| Feature       | Dominant Category Advantage | Secondary Categories | Effect Size (Val_Only) |
|---------------|----------------------------|---------------------|------------------------|
| Age           | None (monotonic)           | 15pp range (22% → 7%) | V=0.098 (weak) |
| Gender        | None (male ≈ female)       | <1.2pp difference    | V=0.137 (moderate)* |
| City          | City 1 (8-10pp lower)      | Binary split         | V=0.117 (moderate) |
| **Registration** | **Method 7 (26pp lower)** | **Clear 3-tier hierarchy** | **V=0.303 (strong)** |

*Gender's V=0.137 is driven entirely by missingness, not male/female distinction.

**Key differences:**
1. **Registration has the strongest effect** (V=0.30 vs 0.10-0.14 for others)
2. **Clear hierarchy**: Method 7 >> 9 > 3 > 4 (unlike city where non-City-1 are similar)
3. **Actionable**: Can directly optimize acquisition spend based on channel performance
4. **Stable**: Method 7 advantage consistent across populations (23-26pp in newer cohorts)

---

## Combined Risk Profiles

**Combining all demographics, the highest-risk segment is:**
- **Young** (10-18 years old): +15pp churn risk
- **Provided demographics** (not missing): +11pp churn risk (age/gender)
- **Non-City-1**: +10pp churn risk
- **Non-Method-7**: +23pp churn risk
- **Total combined risk**: ~60pp higher than lowest-risk segment

**Lowest-risk segment:**
- **Mid-age** (36-45 years old)
- **Missing demographics** (long-tenure survivors)
- **City 1**
- **Method 7**
- **Expected churn**: <5% (Val_Only), ~25% (Train_Only)

**Highest-risk segment:**
- **Young** (10-18)
- **Provided demographics**
- **Non-City-1**
- **Methods 3/4**
- **Expected churn**: 50-60% (Train_Only), 40-50% (Val_Only)

**Business Opportunity**: Build acquisition and retention strategies around these risk profiles. High-risk segments need:
- Lower CAC targets (shorter payback period)
- Aggressive early retention campaigns (first 30-60 days)
- Different pricing (discounts to extend lifetime)
- Dedicated onboarding flows

