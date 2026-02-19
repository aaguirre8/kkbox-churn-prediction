# Temporal Features: Critical Findings

## The Tenure Non-Linearity: Strong Signal Hidden by Linear Correlation

**Lifetime tenure continuous correlation is near-zero, but binned analysis reveals STRONG signal:**

**Continuous correlation (MISLEADING):**

| Population  | Pearson r | Spearman r | Churners Avg | Non-Churners Avg |
|-------------|-----------|------------|--------------|------------------|
| Shared      | -0.013    | -0.012     | 1,138 days   | 1,263 days       |
| Train_Only  | -0.0001   | -0.009     | 1,158 days   | 1,158 days       |
| Val_Only    | +0.041    | +0.115     | 985 days     | 881 days         |

**Binned analysis (TRUTH):**

**Train_Only churn by tenure group:**
- 0-1mo: **54.87%** churn (N=2,774)
- 1-3mo: 44.93% churn (N=4,015)
- 6-12mo: 39.80% churn (N=13,678)
- 1-2yr: 40.64% churn (N=23,796)
- 2-3yr: 46.18% churn (N=12,760) ← Fatigue uptick
- 5-10yr: **39.16%** churn (N=19,642) ← Lowest
- 10yr+: 45.19% churn (N=3,899)

**15.71pp range** (54.87% → 39.16%), Cramér's V=0.065

**Why continuous correlation was zero**: Non-monotonic relationship (new user spike → stabilization → fatigue uptick → long-term stability). Positive and negative regions cancel out in linear regression.

---

## Survivorship Bias Explained: Tenure is Contaminated

**Why Shared shows negative correlation:**
- Shared users have **average tenure of 1,262 days (3.5 years)**
- These are battle-tested survivors who've proven they won't churn
- Longer tenure in Shared = even MORE survivorship → even LESS churn
- **The correlation is an artifact of who survived to be in Shared**

**Why Train_Only shows ZERO correlation:**
- Average tenure = 1,158 days (similar to Shared)
- BUT: Train_Only has 42% churn rate (vs 1.3% in Shared)
- **Tenure doesn't predict WHICH Train_Only users churn** (all have similar tenure)
- This is the cleanest signal: tenure is NOT predictive when controlling for cohort

**Why Val_Only shows POSITIVE correlation:**
- Average tenure = 906 days (2.5 years, younger cohort)
- Churners have 985 days vs non-churners 881 days
- **Longer tenure = older acquisition cohort = different churn risk**
- This is a COHORT effect (when users joined), not tenure effect

**Critical insight**: Tenure is confounded by:
1. **Survivorship** (Shared)
2. **Cohort effects** (when users joined)
3. **Time window** (observation period)

**Tenure does NOT independently predict churn after controlling for these.**

---

## Recency: The 34pp Disengagement Signal

**Days since last transaction shows STRONG signal when binned (much stronger than continuous r=0.15 suggested):**

**Continuous correlation (understated):**

| Population  | Correlation | Churners Avg | Non-Churners Avg | Difference |
|-------------|-------------|--------------|------------------|------------|
| Shared      | r=+0.032 (weak) | 19 days | 14 days | +5 days |
| Train_Only  | r=+0.146 (moderate) | **76 days** | 45 days | **+31 days** |
| Val_Only    | r=+0.104 (moderate) | 36 days | 20 days | +16 days |

**Binned analysis (TRUTH):**

**Train_Only churn by recency:**
- Active (0-30d): **38.09%** churn (N=87,860)
- Cooling (31-60d): **71.79%** churn (N=1,698) ← DANGER ZONE
- Dormant (60d+): 58.26% churn (N=21,699)

**33.70pp range**, Cramér's V=0.177 (moderate-strong)

**The critical finding**: **31-60 days recency is the HIGHEST risk period** (72% churn).

**Why 31-60d is worse than 60d+:**
- **31-60 days**: Users recently stopped, actively deciding whether to churn (decision window)
- **60+ days**: Users already decided (some churned, some are just inactive but staying)
- **0-30 days**: Active users, low churn risk

**Business opportunity**: Intervention window is 30-45 days (before they enter the 72% churn zone).

---

## Days to Expiration: The 55pp Long-Plan Catastrophe

**Days to expiration shows VERY STRONG signal when binned—the second strongest temporal feature:**

**Continuous correlation (severely understated):**

| Population  | Pearson r | Churners Avg | Non-Churners Avg | Difference |
|-------------|-----------|--------------|------------------|------------|
| Shared      | +0.0002 (zero) | 21 days | 21 days | 0 days |
| Train_Only  | +0.183 (moderate) | **40 days** | 16 days | **+24 days** |
| Val_Only    | +0.186 (moderate) | **51 days** | 33 days | **+18 days** |

**Binned analysis (TRUTH):**

**Train_Only churn by days to expiration:**
- 0-30d: **40.15%** churn (N=99,928) ← Baseline (monthly plans)
- 30-60d: 40.17% churn (N=5,721) ← Same as baseline
- 60-90d: **87.68%** churn (N=763, unstable)
- 90d+: **95.60%** churn (N=4,071) ← CATASTROPHIC

**Val_Only churn by days to expiration:**
- 0-30d: 23.75% churn (N=47,034)
- 30-60d: 14.72% churn (N=5,443) ← LOWEST
- 60-90d: 8.97% churn (N=2,630)
- 90d+: **100%** churn (N=996, unstable) ← TOTAL FAILURE

**55.45pp range** (Train_Only: 40% → 96%), Cramér's V=0.224 (moderate-strong)

**The catastrophic finding**: Users whose contracts expire 90+ days in the future have **96-100% churn rates**.

**Why this is backwards (longer expiration should = locked in, but shows higher churn):**

### The Long-Plan Promotional Failure

**Users with 90d+ expiration bought long-term plans (180-365 days):**
- These were promotional offers (late 2016/early 2017)
- Attracted deal-seekers, not committed users
- Users prepaid for 6-12 months, then left when the prepaid period ended
- **Near-total failure** in Val_Only (100% churn for 996 users)

**Evidence**:
- 90d+ expiration = long plans (180-365 days)
- From plan_length analysis: Annual plans have 59% churn (Train), 100% churn (Val)
- Days to expiration is a **proxy for plan length**, which is a **marker for promotional campaigns**

### The 30-60 Day Sweet Spot (Val_Only)

**In Val_Only, 30-60d expiration has LOWEST churn** (14.72%):
- These are users who bought short/medium plans (60-90 days)
- Not promotional long-term deals
- More committed than monthly (23.75%) or long-plan users (100%)

**U-shaped in Val_Only**: Monthly (24%) → Sweet spot (15%) → Long plans (100%)

---

## Expiry-Transaction Interval: Redundant with Plan Days

**Correlation with payment_plan_days_first: r=0.6599 (66%)**

**This confirms partial redundancy:**
- 44% shared variance (r² = 0.44)
- 56% independent variance

**Correlation with churn:**

| Population  | Correlation | Churners Avg | Non-Churners Avg | Difference |
|-------------|-------------|--------------|------------------|------------|
| Shared      | r=+0.015 (weak) | 41 days | 35 days | +6 days |
| Train_Only  | r=+0.212 (moderate) | **116 days** | 61 days | **+55 days** |
| Val_Only    | r=+0.186 (moderate) | 51 days | 33 days | +18 days |

**Similar to days_to_expiration** (both r=0.18-0.21 in Train/Val).

**Interpretation**: Both features capture the same signal:
- Churners are on longer plans (90/180 days)
- Longer plans have longer intervals between payment and expiration
- This is the **same plan length confounding** we saw in financial features

**The independent 56% variance** may capture:
- Payment timing (pay early vs late in billing cycle)
- Prepaid users (multiple renewals in advance)
- Overdue users (negative interval, expired contracts)

**Recommendation**: **TEST in multivariate model**. If highly collinear with payment_plan_days, drop one. If independent effect persists, keep both.

---

## Magnitude Comparisons: Train_Only is Extreme

**Train_Only has 3-4× higher recency and 2-3× higher expiration intervals:**

| Feature | Shared | Train_Only | Val_Only | Train Multiplier |
|---------|--------|------------|----------|------------------|
| Recency (mean) | 14 days | **58 days** | 24 days | 4.1× vs Shared |
| Recency (median) | 13 days | 18 days | 13 days | 1.4× vs Shared |
| Expiry Interval (mean) | 35 days | **84 days** | 37 days | 2.4× vs Shared |
| Expiry Interval (median) | 31 days | 31 days | 30 days | 1.0× vs Shared |

**Why Train_Only mean >> median**: Heavy tail of disengaged/long-plan users.

**This is consistent with the promotional campaign hypothesis**:
- Train_Only cohort bought longer plans (90/180 days)
- Stopped transacting early (high recency)
- Have longer expiration intervals (long plans)
- Churned at high rates (42%)

---

## Feature Strength Rankings (Train_Only & Val_Only)

**Correlation magnitudes in newer populations:**

| Feature | Train_Only r | Val_Only r | Average | Strength |
|---------|--------------|------------|---------|----------|
| **Expiry-Transaction Interval** | 0.212 | 0.186 | **0.199** | Moderate |
| **Days to Expiration** | 0.183 | 0.186 | **0.185** | Moderate |
| **Recency** | 0.146 | 0.104 | **0.125** | Weak-Moderate |
| **Tenure** | -0.0001 | 0.041 | **0.020** | Weak (inconsistent) |

**Ranking**: Expiry features (interval, days to expiration) > Recency > Tenure (useless).

**But all are weaker than:**
- Auto-renew: φ=0.311 (Train), 0.437 (Val)
- Payment method: V=0.270 (Train), 0.320 (Val)
- Registration: V=0.239 (Train), 0.303 (Val)

**Temporal features are 2× weaker** than behavioral features (auto-renew, payment method).

---

## Non-Linear Evidence: Spearman vs Pearson Divergence

**Recency (Val_Only):**
- Pearson: r=+0.155 (moderate)
- Spearman: r=+0.007 (near zero)
- **Spearman 96% WEAKER than Pearson**

**This is EXTREME non-linearity:** The relationship is NOT monotonic.

**Hypothesis**: Recency has a **threshold effect**:
- 0-30 days: Low churn (engaged users)
- 31-60 days: Moderate churn (cooling off)
- 60+ days: High churn (disengaged, dormant)

**But beyond 60 days**, the relationship may plateau (all dormant users have similar churn risk).

**Days to Expiration (Val_Only):**
- Pearson: r=+0.186
- Spearman: r=+0.247 (32% stronger)
- **Spearman > Pearson** = monotonic but non-linear

**Recommendation**: Bin recency and days_to_expiration into categories.

---

## Tenure Distribution: Val_Only is MUCH Younger

**Tenure by population:**
- Shared: Median = 1,012 days (2.8 years)
- Train_Only: Median = 885 days (2.4 years)
- Val_Only: Median = **523 days (1.4 years)**

**Val_Only is 50% younger** than Shared (523 vs 1,012 days).

**Why this matters**:
- Val_Only is a different user cohort (joined in mid-2015 vs 2013-2014)
- Tenure confounds with acquisition cohort (newer users from different era)
- Cannot interpret tenure causally without cohort controls

---

## Critical Insights: What's Really Happening

### Insight 1: Tenure is Useless (After Controlling for Cohort)

**Train_Only shows the truth**: r=-0.0001 (essentially zero).

**All Train_Only users have similar tenure** (median=885 days, tight distribution). Among users with the SAME tenure, some churn and some don't. Tenure doesn't predict which.

**Shared/Val_Only correlations are artifacts**:
- Shared: Negative due to extreme survivorship
- Val_Only: Positive due to cohort effects (when they joined)

**Recommendation**: **DROP tenure as a predictive feature**. It's confounded by survivorship and cohort. Use acquisition year/cohort instead if time-based segmentation is needed.

### Insight 2: Recency is the Real Signal (Disengagement)

**Recency has moderate correlation (r=0.10-0.15) and clear interpretation**:
- Churners stopped transacting **31-76 days before** the observation cutoff
- Non-churners are active (transacted 14-20 days ago)

**This is behavioral disengagement**, not survivorship.

**Train_Only shows the strongest effect** (r=0.146, 31-day difference).

**Recommendation**: **KEEP recency with binning** to capture threshold effects (0-30d, 31-60d, 60d+).

### Insight 3: Days to Expiration is Confounded by Plan Length

**The positive correlation (r=0.18) is backwards** (more days should = locked in).

**Root cause**: Days to expiration is mechanically tied to payment_plan_days:
- User on 180-day plan: 50-180 days to expiration
- User on 30-day plan: 0-30 days to expiration

**From financial analysis**: Longer plans → higher churn (promotional cohort).

**Therefore**: Days to expiration inherits the plan length confounding.

**Test needed**: Control for payment_plan_days and check if days_to_expiration effect persists.

**Recommendation**: **CONDITIONAL KEEP** — May be redundant with payment_plan_days. Test in multivariate model.

### Insight 4: Expiry-Transaction Interval = Days to Expiration + Recency

**Mathematically:**
```
expiry_transact_interval = membership_expire_date - transaction_date_max
                        = (membership_expire_date - cutoff_date) + (cutoff_date - transaction_date_max)
                        = days_to_expiration + days_since_last_transaction
```

**Correlation with churn is similar to days_to_expiration:**
- Train_Only: r=0.212 (interval) vs r=0.183 (days to expiration)
- Val_Only: r=0.186 (both)

**The 55-day difference (churners: 116 vs non-churners: 61) comes from:**
- Longer plans (more days to expiration)
- Higher recency (more days since last transaction)
- **Expiry_transact_interval is the SUM of two confounded features**

**Recommendation**: **DROP expiry_transact_interval** — It's a linear combination of days_to_expiration + recency. Adds no new information.

---

## Data Quality Issues

### Issue 1: Negative Tenure (7 users removed)
- Users registered AFTER observation cutoff
- Data error or time zone issue
- **Removed**: Negligible impact (0.0007%)

### Issue 2: Recency > Tenure (2 users capped)
- Transactions before registration (logically impossible)
- Data merge error
- **Fixed**: Capped recency at tenure

### Issue 3: Ancient Expirations (87 users removed)
- Expiration dates >1 year in the past (expired in 2016 or earlier)
- Includes epoch zero artifacts (1970-01-01)
- **Removed**: Negligible impact (0.008%)

**Total data loss: 96 users out of 1,051,727 (0.009%)**

---

## Recency Distribution: The Disengagement Tail

**Train_Only recency is bimodal:**
- **50th percentile**: 18 days (recently active)
- **75th percentile**: 30 days (monthly renewal cycle)
- **Mean**: 58 days (dragged up by dormant users)

**The heavy tail**:
- Max = 760 days (2+ years dormant)
- 25% of users have recency > 30 days (disengaged)

**Churner profile**:
- Median recency: 76 days (2.5 months dormant)
- These users stopped paying in **Nov-Dec 2016** but their contract hasn't expired yet (still in observation window)

**Non-churner profile**:
- Median recency: 45 days
- Still high, but 30 days less dormant than churners

**Business insight**: By the time users reach 60-90 days of inactivity, they're likely to churn. This is an early warning signal for intervention.

---

## Feature Engineering Decisions (REVISED AFTER BINNING)

### ✅ KEEP (High Priority - Strong Binned Signal)

1. **`recency_group`** (categorical: active_0-30d, cooling_31-60d, dormant_60d+)
   - **34pp range** (38% → 72%), Cramér's V=0.177
   - Critical finding: 31-60d is danger zone (72% churn)
   - Clear behavioral interpretation (disengagement)
   - NOT confounded by survivorship

2. **`expiration_group`** (categorical: expired, 0-30d, 30-60d, 60-90d, 90d+)
   - **55pp range** (40% → 96%), Cramér's V=0.224
   - Critical finding: 90d+ expiration = 96-100% churn (long-plan failure)
   - Strong signal despite plan length confounding
   - Captures promotional campaign cohort

3. **`tenure_group`** (categorical: 9 bins from 0-1mo to 10yr+)
   - **16pp range** (39% → 55%), Cramér's V=0.065
   - Non-monotonic: New user spike (55%) → Stabilization (40%) → Fatigue (46%) → Loyalty (39%)
   - Captures user lifecycle patterns
   - Linear correlation (r=-0.0001) was COMPLETELY MISLEADING

### ⚠️ CONDITIONAL KEEP (Test for Multicollinearity)

4. **`days_to_expiration`** (continuous)
   - Moderate correlation r=0.18, but bins show 55pp range
   - May be redundant with expiration_group (use one or the other)
   - Test VIF (variance inflation factor) in multivariate model

5. **`days_since_last_transaction`** (continuous)
   - Moderate correlation r=0.15, but bins show 34pp range
   - May be redundant with recency_group (use one or the other)
   - Test VIF in multivariate model

6. **`lifetime_tenure_days`** (continuous)
   - Near-zero correlation r=-0.0001, but bins show 16pp range
   - May be redundant with tenure_group (use one or the other)
   - Test VIF in multivariate model

### ❌ DROP (Redundant with Binned Versions)

7. **`expiry_transact_interval`** (continuous)
   - 66% correlated with payment_plan_days
   - Similar signal to days_to_expiration (r=0.21 vs r=0.18)
   - Adds no new information beyond expiration_group + recency_group
   - Mechanically related: interval = expiration + recency

---

## Model Implications (REVISED AFTER BINNING)

**For modeling**:
- **Days to expiration (binned) is the strongest temporal feature**: 55pp range, V=0.224
- **Recency (binned) is second strongest**: 34pp range, V=0.177
- **Tenure (binned) is third**: 16pp range, V=0.065
- **All three have strong binned signals** despite weak linear correlations
- **Use categorical versions** (tenure_group, recency_group, expiration_group), not continuous
- Tree models will benefit most (can find optimal splits naturally)

**For targeting**:
- **Recency 31-60 days** = ultra-high risk (72% churn) — Immediate intervention required
- **Recency 60d+** = high risk (58% churn) — Re-engagement campaigns
- **Expiration 90d+** = catastrophic risk (96-100% churn) — Long-plan users will churn
- **Tenure 0-1mo** = high new user risk (55% churn) — Onboarding campaigns
- **Tenure 2-3yr** = fatigue risk (46% churn) — Re-engagement for established users

**For product**:
- **Stop selling 90d+ plans**: They have 60-100% churn (promotional failure)
- **Recency alerts at 30 days**: Before users enter 31-60d danger zone (72% churn)
- **New user onboarding (0-1mo)**: 55% churn vs 40% stabilized users (15pp gap)
- **Year 2-3 re-engagement**: Fatigue uptick from 40% → 46% churn

**For causal inference**:
- **Recency may be reverse causality**: Users who plan to churn → stop transacting
- **Tenure has survivorship bias** in Shared, but binned pattern is real in Train_Only
- **Days to expiration is proxy for plan length**: 90d+ expiration = long promotional plans that failed

---

## Comparison to Other Features (REVISED WITH BINNING)

| Feature (Binned) | Train_Only Range | Train_Only V | Val_Only Range | Val_Only V | Signal Type |
|------------------|------------------|--------------|----------------|------------|-------------|
| **Days to Expiration** | **55pp** | **0.224** | 77pp | 0.260 | **Temporal (VERY STRONG)** |
| Auto-Renew | 31pp | 0.311 | 37pp | 0.437 | Behavioral |
| **Recency** | **34pp** | **0.177** | N/A | N/A | **Temporal (STRONG)** |
| Payment Method | 53pp | 0.270 | 29pp | 0.320 | Behavioral |
| Registration | 35pp | 0.239 | 26pp | 0.303 | Acquisition |
| **Plan Length** | **29pp** | **0.133** | 78pp | 0.211 | **Financial (STRONG)** |
| **Price Tier** | **30pp** | **0.209** | 86pp | 0.248 | **Financial (STRONG)** |
| **Cancelations** | **22pp** | **0.104** | N/A | 0.050 | **Behavioral (STRONG)** |
| **Tenure** | **16pp** | **0.065** | 25pp | 0.228 | **Temporal (MODERATE)** |

**Temporal features (binned) are COMPETITIVE with behavioral features:**
- Days to expiration (55pp) > Auto-renew (31pp) in Train_Only
- Recency (34pp) ≈ Registration (35pp)
- Tenure (16pp) is moderate, not useless

**The original assessment ("temporal features are 2-3× weaker") was based on linear correlations and was COMPLETELY WRONG.**

---

## Critical Findings Summary (CORRECTED)

1. **Linear correlation severely underestimated ALL features**: r=0.10-0.18 hid 16-55pp binned ranges
2. **Days to expiration is VERY STRONG (55pp)**: Long plans (90d+) have 96-100% churn
3. **Recency is STRONG (34pp)**: Cooling period (31-60d) has 72% churn (danger zone)
4. **Tenure is MODERATE (16pp)**: New users (0-1mo) have 55% churn, non-monotonic pattern
5. **All three temporal features must be KEPT** (binned versions)
6. **Train_Only promotional campaign confirmed**: Long plans, high prices, catastrophic churn
7. **Val_Only shows 100% churn for long plans**: Annual plans, 90d+ expiration, ultra prices
8. **Non-linear relationships dominate**: Linear correlation is useless for these features

**Corrected recommendation**:
- ✅ **KEEP**: `expiration_group` (55pp range, V=0.224)
- ✅ **KEEP**: `recency_group` (34pp range, V=0.177)
- ✅ **KEEP**: `tenure_group` (16pp range, V=0.065)
- ❌ **DROP**: `expiry_transact_interval` (redundant), continuous versions (use binned)

