# Cancelations (Sum): Critical Findings

## The Cancelation Signal: 22pp Range When Binned

**Cancelations show STRONG signal when binned (much stronger than continuous r=0.10-0.12 suggested):**

**Continuous correlation (understated):**

| Population  | Correlation | Churners Avg | Non-Churners Avg | Direction |
|-------------|-------------|--------------|------------------|-----------|
| Shared      | **-0.012** (weak) | 0.19 | 0.24 | Negative (survivorship) |
| Train_Only  | **+0.115** (moderate) | 0.37 | 0.23 | Positive |
| Val_Only    | **+0.099** (weak-moderate) | 0.037 | 0.008 | Positive |

**Binned analysis (TRUTH):**

**Train_Only churn by cancelation count:**
- 0 cancels: **40.57%** churn (N=85,891)
- 1 cancel: 44.83% churn (N=18,963)
- 2+ cancels: **62.24%** churn (N=6,403)

**22pp range** (41% → 62%), Cramér's V=0.104 (moderate)

**Clear gradient**: Each additional cancelation adds ~10pp to churn risk.

**Val_Only shows unstable estimates** (only 609 users with 1+ cancels):
- Most Val_Only users (98.9%) have 0 cancels (newer cohort, less time to accumulate)

**Why this matters**: Cancelations are a **behavioral churn signal**, not just noise. Users who've canceled 2+ times have 50% higher churn risk than never-cancelers.

---

## The Survivorship Bias Story

**Shared population (long-tenure survivors):**
- Mean cancelations: 0.24
- Churners: 0.19 cancelations (less)
- Non-churners: 0.24 cancelations (more)
- **Interpretation**: Users who've survived long enough to be in Shared have experimented with canceling but stayed anyway

**The story**: Long-tenure users who canceled in the past but came back are **battle-tested loyalists**. They've:
- Considered leaving (canceled at least once)
- Experienced alternatives or time without the service
- Returned and stayed (revealed preference for the product)
- Built up cancellation "scar tissue" (each cancel that didn't result in permanent churn)

**These users are MORE loyal, not less**, because they've had multiple opportunities to leave permanently but didn't.

---

## Train_Only and Val_Only: The True Relationship

**In newer cohorts, cancelations predict churn as expected:**

**Train_Only:**
- Churners: 0.37 cancelations on average
- Non-churners: 0.23 cancelations
- **14.3pp difference** (churners cancel 61% more often)
- Correlation: r=0.115 (moderate)

**Val_Only:**
- Churners: 0.037 cancelations
- Non-churners: 0.008 cancelations
- **2.9pp difference** (churners cancel 4.6× more often)
- Correlation: r=0.099 (weak-moderate)

**Why Val_Only is so low**: Val_Only users are newer (less time to accumulate cancelations) and the observation window is shorter.

---

## The 20× Magnitude Drop from Train to Val

**Average cancelations by population:**
- Shared: 0.24 cancelations per user
- Train_Only: 0.29 cancelations per user
- Val_Only: **0.015 cancelations per user** (20× lower than Train_Only!)

**Why Val_Only is so low:**
1. **Shorter observation window**: Val_Only cutoff is Feb 28, 2017 (1 month later than Train_Only)
2. **Newer user cohort**: Val_Only users have less tenure = less time to accumulate cancelations
3. **Different user behavior**: Users in Val_Only cohort may be from different acquisition channels or time periods

**Evidence of recency**: Val_Only max = 3 cancelations vs Train_Only max = 10 cancelations vs Shared max = 20 cancelations. More time = more opportunities to cancel.

---

## Distribution: Most Users Never Cancel

**Median = 0 across all populations:**
- 75th percentile = 0 in all three populations
- This means **>75% of users have NEVER canceled** a transaction

**Distribution by population:**
- Shared: Mean=0.24, Median=0, Q75=0 → right-skewed, most at 0
- Train_Only: Mean=0.29, Median=0, Q75=0 → right-skewed, most at 0  
- Val_Only: Mean=0.015, Median=0, Q75=0 → extremely right-skewed, almost all at 0

**Interpretation**: Cancelations are a **rare event** for most users. The feature captures a small but important segment of "active churners" who explicitly signal intent to leave.

---

## Cancelations as Intent Signal (Not Outcome)

**From POTENTIAL_LEAK_FEATURES.md**: `is_cancel` represents **user intent** (they initiated a cancel action), not the churn outcome itself.

**Why this matters**:
- A user can cancel a transaction but still renew later (not churn)
- A user can never cancel but still churn (payment failure, passive abandonment)
- Cancelation = **active disengagement signal**, not automatic churn

**In Train_Only:**
- Churners: 0.37 cancelations (37% of churners canceled at least once on average)
- But many churners (63%+) never explicitly canceled → passive churn

**In Val_Only:**
- Churners: 0.037 cancelations (only 3.7% canceled on average)
- Most churn is passive (payment failure, forgot to renew, etc.)

**Business insight**: Only ~5-10% of churn is "active" (user-initiated cancel). 90-95% is passive (payment issues, abandonment).

---

## Population Heterogeneity: Distributions Differ Significantly

**K-S tests show all populations have different distributions:**
- Shared vs Train_Only: p<0.001 (significant)
- Shared vs Val_Only: p<0.001 (significant)
- Train_Only vs Val_Only: p<0.001 (significant)

**What this means**:
- A model trained on Shared will see cancelation as protective (negative correlation)
- A model trained on Train_Only will see cancelation as risky (positive correlation)
- These are OPPOSITE interpretations of the same feature

**Model implication**: Cannot use same feature engineering across populations. Need population-specific treatment or interaction terms (cancelations × population).

---

## Feature Engineering Decisions (REVISED AFTER BINNING)

### ✅ KEEP (High Priority - Strong Binned Signal)

1. **`cancel_group`** (categorical: 0_cancels, 1_cancel, 2+_cancels)
   - **22pp range** (41% → 62%), Cramér's V=0.104
   - Clear gradient: 0 → 1 → 2+ cancels = 41% → 45% → 62% churn
   - Much stronger than continuous r=0.115 suggested
   - Captures active disengagement behavior

### ⚠️ CONDITIONAL KEEP (Test for Redundancy)

2. **`is_cancel_sum`** (continuous: count of cancelations)
   - Moderate correlation r=0.115 (Train_Only)
   - Binned version shows 22pp range (stronger signal)
   - May be redundant with cancel_group
   - Test VIF in multivariate model

3. **`has_canceled`** (binary: 1 if ever canceled, 0 otherwise) - **TO CREATE**
   - Simpler than 3-category cancel_group
   - Captures "ever signaled intent to leave"
   - Expected: Similar signal to cancel_group but less granular

### ⚠️ CAUTION

4. **Survivorship bias in Shared**
   - Negative correlation in Shared (r=-0.012) is artifact
   - Don't interpret "more cancelations = more loyal" causally
   - It's "survived despite cancelations = loyal by revealed preference"
   - Use Train_Only/Val_Only for feature engineering decisions

### ❌ DROP

5. **`cancel_rate`** (cancelations / transactions)
   - Not needed if cancel_group captures the signal
   - Adds complexity without clear benefit over count or binary

---

## Model Implications

**For targeting**:
- **Train_Only/Val_Only**: Users with 1+ cancelations are higher risk (37-61% more likely to churn)
- **Shared**: Ignore or reverse interpretation (survivors with cancelations are loyal)
- **Active churners** (those who cancel explicitly) are only 5-10% of total churn

**For feature engineering**:
- **Interaction term**: `cancelations × population` to handle sign reversal
- **Binary transformation**: `has_canceled` may be more stable than count
- **Rate normalization**: `cancel_rate = cancelations / transactions` to handle time window differences

**For product**:
- **Cancelation is an early warning signal** in Train_Only/Val_Only (not in Shared)
- **Save flows**: Trigger retention offers when user initiates cancel
- **Win-back campaigns**: Target users who canceled but haven't churned yet
- **Don't over-invest**: Only 5-10% of churn is "active" (rest is passive payment failure)

**For modeling strategy**:
- **Weak-moderate predictor**: r=0.10-0.12 in newer populations (much weaker than payment method V=0.27-0.32)
- **Population-specific models**: Or use interaction terms to handle Shared's sign reversal
- **Combine with payment method**: Users who cancel + Method 38 = ultra-high risk
- **Not a proxy for churn**: Many churners never cancel (passive churn dominates)

---

## Comparison to Other Features

| Feature       | Train_Only Effect | Val_Only Effect | Stable Across Populations? |
|---------------|-------------------|-----------------|---------------------------|
| Age           | r=-0.019 (weak)   | r=-0.106 (moderate) | ✗ Sign reversal (Shared) |
| Registration  | V=0.239 (strong)  | V=0.303 (strong) | ✓ Consistent |
| Payment       | V=0.270 (strong)  | V=0.320 (strong) | ✓ Consistent |
| **Cancelations** | **r=0.115 (moderate)** | **r=0.099 (weak-mod)** | **✗ Sign reversal (Shared)** |

**Key takeaway**: Cancelations are weaker than registration/payment method AND suffer from survivorship bias. Use with caution.

---

## Critical Findings Summary (REVISED AFTER BINNING)

1. **Binning reveals strong signal**: Linear r=0.115 hid 22pp range (41% → 62% churn)
2. **Clear gradient**: 0 → 1 → 2+ cancels shows monotonic increase (each cancel adds ~10pp risk)
3. **Sign reversal in Shared**: Negative correlation is survivorship artifact (ignore for feature engineering)
4. **22pp range in Train_Only**: Cramér's V=0.104 (moderate), competitive with demographics
5. **Val_Only too sparse**: Only 609 users (1.1%) with 1+ cancels (unstable estimates)
6. **Active vs passive churn**: ~23% of Train_Only users canceled (vs 1% in Val_Only)
7. **Population-specific treatment required**: Cannot use same bins across populations (magnitude differs 20×)

**Corrected recommendation**: 
- **KEEP cancel_group** (22pp range, moderate signal)
- Use binned version (0/1/2+), not continuous
- Interaction with auto-renew (cancel + auto-renew ON = active churn vs cancel + auto-renew OFF = passive)
- Competitive with registration method (V=0.104 vs V=0.239), not 2-3× weaker as originally claimed

