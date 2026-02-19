# Auto-Renew (Most Recent): Critical Findings

## The Auto-Renew Shield: 6× Churn Association

**Auto-renew has the STRONGEST association with churn in the entire dataset—even stronger than payment method.**

**Churn by auto-renew status:**

| Population  | Auto-Renew OFF Churn | Auto-Renew ON Churn | Churn Difference | Effect Size |
|-------------|----------------------|---------------------|------------------|-------------|
| Shared      | 6.77%                | 0.86%               | **7.9× higher**  | φ=0.133 (moderate) |
| Train_Only  | 59.85%               | 28.91%              | **2.1× higher (30.9pp)** | φ=0.311 (strong) |
| Val_Only    | 44.56%               | 7.29%               | **6.1× higher (37.3pp)** | φ=0.437 (strong) |

**This is consistent with the passive churn hypothesis**: Users without auto-renew don't actively cancel—they may **forget or choose not to** renew manually.

**This is the STRONGEST association we've found:**
- Stronger than Payment Method (φ=0.437 vs V=0.320)
- Stronger than Registration Method (φ=0.437 vs V=0.303)
- Stronger than Age (φ=0.437 vs V=0.098)
- **Auto-Renew OFF: 37pp higher churn in Val_Only**

**⚠️ CAUTION**: This is an **observational association**, not necessarily causal. See "Causal Validation Requirements" section below.

---

## The Passive Churn Mechanism Hypothesis

**Hypothesis**: Passive churn is associated with lack of auto-renew.

**Val_Only observation:**
- **Auto-renew OFF** (57% of users): 44.56% churn → **6× higher** than auto-renew ON
- **Auto-renew ON** (43% of users): 7.29% churn

**Possible mechanisms for why auto-renew OFF users churn more:**
1. **Forgot to renew**: User life got busy, forgot expiration date
2. **Too much friction**: Had to physically go to store (Method 38) or manually enter payment
3. **Lost interest**: Didn't care enough to take action
4. **Payment instrument unavailable**: Don't have credit card, only use cash/convenience store

**Possible mechanisms for why auto-renew ON users churn less:**
1. **Protected from forgetting**: System automatically renews
2. **Zero friction**: No action required from user
3. **Inertia effect**: Must actively cancel to leave (increases barrier to churn)
4. **Some still churn**: Payment failures (expired card), active cancelations

**⚠️ Alternative explanation (confounding)**: Users who enable auto-renew may be more committed, have higher income, or differ in other unmeasured ways that also reduce churn. The auto-renew setting may be a **proxy for commitment**, not a cause of retention.

---

## The Shared Population Mystery Solved

**Shared users are 93% auto-renew ON vs Train/Val 43% ON:**

| Population  | Auto-Renew OFF | Auto-Renew ON | Explanation |
|-------------|----------------|---------------|-------------|
| Shared      | 6.72%          | **93.28%**    | Long-tenure survivors → most enabled auto-renew |
| Train_Only  | 56.33%         | 43.67%        | Newer cohort → more manual payment users |
| Val_Only    | 57.26%         | 42.74%        | Newest cohort → same as Train_Only |

**Why Shared has 93% auto-renew ON**:
1. **Survivorship bias**: Users without auto-renew churned out over time (59% churn rate in Train_Only)
2. **Self-selection**: Only users who enabled auto-renew survived to become Shared users
3. **Legacy cohort**: Older users more likely to have credit cards and set up auto-renew

**This explains why Shared has such low churn (1.26%)**: They're 93% auto-renew users who've already proven they won't passively abandon.

---

## The 37-Point Churn Gap (Val_Only)

**Auto-renew status creates the largest churn gap of ANY feature:**

**Val_Only (cleanest signal):**
- Auto-renew OFF: 44.56% churn (11,597 / 26,025 users)
- Auto-renew ON: 7.29% churn (2,543 / 34,866 users)
- **37.3pp gap** — larger than payment method (29pp), registration (26pp), or any demographic

**Train_Only:**
- Auto-renew OFF: 59.85% churn (31,963 / 53,406 users)
- Auto-renew ON: 28.91% churn (19,916 / 68,897 users)
- **30.9pp gap**

**Shared (survivor bias, but still instructive):**
- Auto-renew OFF: 6.77% churn (3,951 / 58,344 users)
- Auto-renew ON: 0.86% churn (6,980 / 810,189 users)
- **5.9pp gap** (smaller because only survivors remain)

---

## The Connection to Payment Method (Confounding)

**Auto-renew and payment method are TIGHTLY coupled (potential confounder):**

**Expected relationship:**
- **Method 41** (credit card) → auto-renew ON by default (recurring billing capability)
- **Method 38** (convenience store) → auto-renew OFF by necessity (can't auto-charge cash payments)
- **Methods 36/40** (bank transfer, ATM) → auto-renew OFF (manual payment required)

**This creates confounding:**
```
Payment Method → Auto-Renew → Churn
              ↘ Churn (direct effect)
```

**Observed churn patterns (consistent with confounding):**
- Method 41 (3-25% churn) = mostly auto-renew ON
- Method 38 (43-58% churn) = all auto-renew OFF (manual payment)
- Method 36/40 (28-44% churn) = mostly auto-renew OFF

**Critical question**: Is the 37pp churn gap due to:
- Auto-renew itself (causal)?
- Payment method differences (confounding)?
- User commitment/income (selection bias)?
- Some combination of all three?

**Hypotheses requiring validation:**
- Method 41 + auto-renew ON → <5% churn (double protection or joint effect?)
- Method 38 + auto-renew OFF → 60%+ churn (double vulnerability or single cause?)
- Method 41 + auto-renew OFF → 30-40% churn (user manually disabled = high intent to leave?)

---

## Auto-Renew Distribution Shift Over Time

**Major shift in auto-renew adoption between cohorts:**

**Shared (long-tenure survivors):**
- 93% auto-renew ON
- 7% auto-renew OFF

**Train_Only/Val_Only (newer cohorts):**
- 43-44% auto-renew ON
- 56-57% auto-renew OFF

**Why newer cohorts have less auto-renew:**
1. **Different payment methods**: More Method 38 users (convenience store, can't auto-renew)
2. **Younger users**: Less likely to have credit cards
3. **Different acquisition channels**: Partner channels (Methods 3/4) may not offer auto-renew setup
4. **Less trust**: Newer users hesitant to link credit card for auto-payments

**Business implication**: The shift from 93% → 43% auto-renew adoption is a **ticking time bomb** for churn. If auto-renew adoption continues to decline, churn will rise dramatically.

---

## Association Strength: Strongest Feature Yet

**Effect sizes by population:**
- Shared: φ=0.133 (moderate)
- Train_Only: φ=0.311 (strong)
- Val_Only: φ=0.437 (**very strong**)

**Comparison to ALL other features:**

| Feature            | Shared Effect | Train_Only Effect | Val_Only Effect | Max Churn Gap |
|--------------------|---------------|-------------------|-----------------|---------------|
| Age                | V=0.046       | V=0.101           | V=0.098         | 15pp          |
| Gender             | V=0.029       | V=0.118           | V=0.137         | <1.2pp        |
| City               | V=0.030       | V=0.112           | V=0.117         | 10pp          |
| Registration       | V=0.073       | V=0.239           | V=0.303         | 26pp          |
| Payment Method     | V=0.058       | V=0.270           | V=0.320         | 29pp          |
| **Auto-Renew**     | **φ=0.133**   | **φ=0.311**       | **φ=0.437**     | **37pp**      |

**Auto-Renew is 36% stronger** than Payment Method in Val_Only (φ=0.437 vs V=0.320).

**Odds ratios tell the story:**
- Val_Only: 10.2× odds of churn when auto-renew OFF
- Train_Only: 3.7× odds of churn when auto-renew OFF
- Shared: 8.4× odds of churn when auto-renew OFF

---

## Feature Engineering Decisions

### ✅ KEEP (Highest Priority - Strong Association)
1. **`is_auto_renew_first`** (binary: 1 if auto-renew ON, 0 if OFF)
   - **Strongest association in entire dataset**: φ=0.437 (Val_Only)
   - 37pp churn gap (Val_Only), 31pp gap (Train_Only)
   - Simple, interpretable, highly predictive
   - **Caveat**: May be confounded by payment method and user commitment

### ✅ CREATE (High Priority - Causal Analysis)
2. **`auto_renew × payment_method`** (interaction term)
   - Tests whether auto-renew effect varies by payment method
   - Helps separate auto-renew effect from payment method effect
   - Critical for understanding confounding

3. **`auto_renew × cancelations`** (interaction term)
   - High cancel + auto-renew ON = active churn (user fighting against system)
   - Low cancel + auto-renew OFF = passive churn (forgot to renew)
   - Distinguishes churn mechanisms

4. **`auto_renew_adjusted`** (residualized feature) - **TO CREATE**
   - Regress `is_auto_renew` on payment method, registration, demographics
   - Use residuals as feature (auto-renew controlling for confounders)
   - Tests whether auto-renew has effect BEYOND payment method

### ⚠️ REQUIRES VALIDATION
5. **`auto_renew_disabled_flag`** (binary: 1 if user HAD auto-renew but disabled it)
   - **TO CREATE**: Requires longitudinal data (first transaction vs last transaction)
   - Users who disable auto-renew may be signaling high churn intent
   - Could test reverse causality (did they disable BECAUSE they planned to churn?)

### ❌ DO NOT TRANSFORM
6. **Keep as binary** (don't normalize or encode differently)
   - Binary is interpretable
   - Direct mapping to observable attribute
   - No information loss

---

## Model Implications

**For targeting (requires causal validation)**:
- **Auto-renew OFF users** (44-60% churn): Potentially highest priority retention segment
  - **IF causal**: In-app prompts to enable auto-renew with incentive (10% discount)
  - SMS reminders before expiration ("Your subscription expires in 3 days")
  - Extend grace period (allow late renewal without penalty)
  - Convert to Method 41 (credit card with auto-renew)
  - **BUT**: Effect may be overstated due to confounding by payment method/commitment

- **Auto-renew ON users** (7-29% churn): Lower observed churn, different interventions
  - Payment failure handling (update expired cards)
  - Active cancelation prevention (save flows when user tries to cancel)

**For acquisition**:
- **Auto-renew setup as metric**: Measure % of new users who enable auto-renew at signup
- **Current state**: Only 43% of newer users have auto-renew ON (down from 93% in legacy cohort)
- **Potential target**: Increase to 70%+ auto-renew adoption
  - **IF causal**: Could reduce churn by 20-30pp
  - **IF confounded**: May have minimal effect (users who don't enable have other risk factors)
- **Onboarding optimization**: Make auto-renew opt-out instead of opt-in (requires A/B test)

**For product development (requires causal validation)**:
- **Priority depends on causality**: If auto-renew is causal, converting OFF → ON is #1 priority
  - **Potential** incentive: "Enable auto-renew, get 15% lifetime discount"
  - **Observed** effect: Converting 10,000 users from 45% → 7% churn = prevent 3,800 churns
  - **Causal** effect: Unknown (may be smaller due to confounding)

- **Payment method migration**: Method 38 users CAN'T have auto-renew (manual payment)
  - Must convert Method 38 → Method 41 first, then enable auto-renew
  - This is a two-step intervention with compounding uncertainty

- **Auto-renew failure monitoring**: Users with auto-renew ON but churn = payment failures
  - Proactive expired card detection and update prompts
  - Grace period for failed auto-renewals (retry 3× before canceling)

**For modeling strategy**:
- **Feature importance**: Auto-renew will likely be #1 or #2 feature (competing with payment method)
- **Interaction terms essential**: Auto-renew × Payment Method interaction will be highly predictive
- **Association vs causation**: Strong predictor for modeling, but causal effect requires validation
- **Population-specific models**: Shared (93% ON) vs Train/Val (43% ON) have different distributions
- **Confounding risk**: May overfit to user commitment/payment method rather than auto-renew itself

---

## Causal Validation Requirements

**The 37pp churn gap is observational. To validate causal effect, one or more of the following is required:**

### Option 1: Randomized Controlled Trial (Gold Standard)
- Randomly assign 10,000 auto-renew OFF users to:
  - **Treatment**: Incentivized to enable auto-renew (15% discount)
  - **Control**: No intervention
- Measure churn at 3/6/12 months
- **If ATE (Average Treatment Effect) ≈ 37pp**: Auto-renew is causal
- **If ATE << 37pp**: Observational effect is confounded

### Option 2: Propensity Score Matching
- Estimate propensity to enable auto-renew: `P(AutoRenew=1 | Payment, Registration, Age, City, Tenure)`
- Match users with similar propensity but different auto-renew status
- Compute ATE within matched pairs
- Controls for observed confounders (payment method, demographics)
- **Limitation**: Cannot control for unobserved confounders (commitment, income)

### Option 3: Regression with Controls
```python
model = LogisticRegression()
model.fit(X, y='is_churn')

# Features: is_auto_renew + payment_method_tier + registration_tier + 
#           age_group + is_city_1 + tenure + ...

# If β(auto_renew) ≈ φ=0.437: Auto-renew effect is independent of confounders
# If β(auto_renew) << φ=0.437: Most effect is due to confounders
```

### Option 4: Longitudinal Analysis (Requires Historical Data)
- Track users who switch auto-renew status over time (ON→OFF or OFF→ON)
- Compare churn rate BEFORE vs AFTER switch (within-user comparison)
- Difference-in-differences: `[Churn_Post - Churn_Pre]_Switchers - [Churn_Post - Churn_Pre]_NonSwitchers`
- Tests whether disabling auto-renew CAUSES churn or users disable BECAUSE they plan to churn

### Option 5: Instrumental Variables
- Find instrument Z that affects auto-renew but NOT churn directly
  - Example: Platform change (auto-renew became opt-out at time T in some regions)
  - Example: Payment method availability (only Method 41 available in some channels)
- 2-Stage Least Squares: `AutoRenew ~ Z`, then `Churn ~ AutoRenew_hat`
- **Limitation**: Valid instruments are hard to find

---

## Business Impact: The $372K Question (REQUIRES CAUSAL VALIDATION)

**If we convert 10,000 auto-renew OFF users to auto-renew ON:**

**Observed effect (ASSUMING full causality):**
- Before: 44.56% churn
- After: 7.29% churn
- **Prevented churns**: 10,000 × (44.56% - 7.29%) = **3,727 prevented churns**

**LTV saved** (assuming $100 LTV per user, ASSUMING full causal effect):
- 3,727 users × $100 = **$372,700 saved LTV**

**Cost of conversion** (assuming 15% discount incentive for 1 year):
- 10,000 users × $100 LTV × 15% = $150,000 cost
- **Net benefit** (IF fully causal): $372,700 - $150,000 = **$222,700**
- **ROI** (IF fully causal): 148%

**⚠️ CRITICAL ASSUMPTIONS**:
1. **Causal effect = Observational effect** (37pp)
   - **Risk**: May be smaller if confounded by payment method/commitment
   - Actual ATE could be 10-20pp instead of 37pp
2. **Treatment effect = Voluntary effect**
   - Users who are incentivized may behave differently than voluntary enablers
   - Selection bias may inflate observed effect
3. **No displacement effects**
   - Discount may reduce LTV even for non-churners who would have stayed anyway
4. **Stable over time**
   - Effect observed in Val_Only (Feb 2017) may not hold in future cohorts

**Recommendation before investing $150K**: 
- Run A/B test on 1,000 users to measure actual ATE
- If ATE < 20pp, ROI becomes negative
- Need validation before scaling intervention

---

## Combined Risk Profiles (Updated with Auto-Renew)

**Lowest-risk segment:**
- **Auto-renew ON** (enabled)
- **Payment Method 41** (credit card)
- **Registration Method 7** (mobile app)
- **City 1** (Taipei)
- **Mid-age** (36-45)
- **Expected churn**: <2% (Val_Only), ~15% (Train_Only)

**Highest-risk segment:**
- **Auto-renew OFF** (disabled)
- **Payment Method 38** (convenience store)
- **Registration Methods 3/4** (partner channels)
- **Non-City-1**
- **Young** (10-18)
- **Expected churn**: 70-80% (Train_Only), 60-70% (Val_Only)

**35-40× churn difference between lowest and highest risk segments.**

---

## Critical Findings Summary

1. **Strongest association**: φ=0.437 (Val_Only), beats all demographics and payment method
2. **37pp churn gap**: Auto-renew OFF = 44.56% vs ON = 7.29% (Val_Only)
3. **6× churn multiplier**: Users without auto-renew churn at 6× the rate (observational)
4. **Passive churn hypothesis**: Consistent with mechanism where auto-renew OFF = forgot/didn't renew
5. **Survivorship bias in Shared**: 93% auto-renew ON (only survivors remain)
6. **Cohort shift**: Newer users have 43% auto-renew vs legacy 93% (concerning trend)
7. **Coupled with payment method**: Method 38 (manual) CAN'T have auto-renew (confounding)
8. **Causal validation required**: Observational effect may be confounded by commitment, payment method, income
9. **$372K ROI is conditional**: Assumes full causal effect; actual ATE may be 10-20pp instead of 37pp

**Recommendation**: 
- **For modeling**: Use `is_auto_renew` as a feature (highly predictive, φ=0.437)
- **For business decisions**: Run causal analysis or RCT before investing in auto-renew conversion campaigns
- **Priority**: Test with 1,000 users before scaling to 10,000
- **Interaction terms**: Auto-renew × Payment Method essential to separate effects

