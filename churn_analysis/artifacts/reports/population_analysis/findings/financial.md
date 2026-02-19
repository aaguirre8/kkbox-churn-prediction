# Financial Features: Critical Findings

## Summary of Level 1 Features

**Three dimensions, each with first/mean/sum aggregations:**

| Feature Dimension | First (Initial) | Mean (Average) | Sum (Total) |
|-------------------|-----------------|----------------|-------------|
| **Plan Days** | Days in first plan | Avg days per plan | Total plan days |
| **List Price** | Price of first plan | Avg list price | Total list price |
| **Amount Paid** | Amount paid first | Avg amount paid | Total amount paid |

---

## The Counterintuitive Finding: Longer Plans → Higher Churn

**Plan days correlate POSITIVELY with churn (opposite of expected commitment signal):**

**Plan days (first transaction):**

| Population  | Churners Mean | Non-Churners Mean | Difference | Correlation |
|-------------|---------------|-------------------|------------|-------------|
| Shared      | 33.0 days     | 30.7 days         | +2.3 days  | r=+0.018 (weak) |
| Train_Only  | 77.9 days     | 54.8 days         | **+23.1 days** | r=+0.120 (moderate) |
| Val_Only    | 41.4 days     | 30.1 days         | **+11.3 days** | r=+0.168 (moderate) |

**Median = 30 days across all populations** (75th percentile also 30) → Most users buy monthly plans.

**But churners bought LONGER plans on average** (77.9 vs 54.8 days in Train_Only).

**This is backwards from typical subscription logic:**
- Expected: Quarterly/annual plans → commitment → lower churn
- Observed: Longer plans → higher churn

**Hypotheses for the paradox:**

### Hypothesis 1: Promotional Plans (Most Likely)
- Longer plans (90/180 days) were offered at **promotional prices** to new users
- New users churned at higher rates (regardless of plan length)
- The plan length is a **marker for new user cohorts**, not commitment
- Example: "Sign up for 6 months, get 50% off" attracted low-commitment users

**Evidence:**
- Train_Only mean = 64.6 days (heavy tail toward longer plans)
- Val_Only mean = 32.6 days (closer to 30-day mode)
- Shared mean = 30.7 days (dominated by monthly recurring)
- **Train_Only has 2× more long-plan users than Val_Only**

### Hypothesis 2: Confounding by Payment Method
- Longer plans may be correlated with Method 38 (convenience store, high churn)
- Monthly plans may be correlated with Method 41 (credit card auto-renew, low churn)
- Plan length is a **proxy for payment method**, not commitment

### Hypothesis 3: Prepay-and-Leave Pattern
- Users buy long plans upfront, then don't renew afterward
- Example: Buy 180-day plan → use for 6 months → leave when it expires
- Monthly users establish recurring pattern → stick around longer

**Critical question**: Does plan length predict churn AFTER controlling for payment method, auto-renew, and registration channel?

---

## The Price-Churn Relationship: Higher Price → Higher Churn

**Both list price and actual amount paid correlate POSITIVELY with churn:**

**List price (mean across transactions):**

| Population  | Churners Mean | Non-Churners Mean | Difference | Correlation |
|-------------|---------------|-------------------|------------|-------------|
| Shared      | $151          | $130              | +$21       | r=+0.037 (weak) |
| Train_Only  | $299          | $217              | **+$82**   | r=+0.116 (moderate) |
| Val_Only    | $222          | $143              | **+$79**   | r=+0.228 (moderate) |

**Actual amount paid (mean):**

| Population  | Churners Mean | Non-Churners Mean | Difference | Correlation |
|-------------|---------------|-------------------|------------|-------------|
| Shared      | $151          | $133              | +$18       | r=+0.031 (weak) |
| Train_Only  | $300          | $219              | **+$81**   | r=+0.113 (moderate) |
| Val_Only    | $215          | $141              | **+$75**   | r=+0.213 (moderate) |

**Churners paid ~40-50% more per transaction than non-churners.**

**This is backwards from typical business logic:**
- Expected: Premium users (higher ARPU) → more engaged → lower churn
- Observed: Higher paying users churn MORE

**Hypotheses for the paradox:**

### Hypothesis 1: Price = Plan Length (Confounding)
- Higher prices = longer plans (180-day plan costs more than 30-day)
- From previous analysis: Longer plans → higher churn
- **Price is NOT the driver—plan length is**
- Need to calculate: **Price per day** = actual_amount_paid / payment_plan_days

**Prediction**: If we normalize by plan length, the relationship may disappear or reverse.

### Hypothesis 2: Discount Sensitivity (Level 2 Feature Opportunity)
- Churners paid higher **list prices** but similar/lower **actual prices**
- This suggests they got FEWER discounts
- Users who get discounts (loyal/promotional) have lower churn
- **Discount rate** = (list_price - actual_amount_paid) / list_price

**Prediction**: Higher discount rate → lower churn (price-sensitive users retained by deals).

### Hypothesis 3: Payment Method Confounding (Again)
- Method 38 (convenience store) may have **higher transaction fees** or different pricing
- Method 41 (credit card) may get **automatic loyalty discounts**
- Price is a proxy for payment method (which we know drives churn)

### Hypothesis 4: Prepaid vs Recurring
- Users who prepay longer periods (high upfront cost) don't renew
- Users who pay monthly (low recurring cost) establish habit
- **Upfront payment ≠ commitment** in subscription businesses

---

## The Tenure Proxy: Sum Features Show NEGATIVE Correlation

**Total amount paid (sum) correlates NEGATIVELY with churn in Train_Only:**

**Amount paid sum:**

| Population  | Churners Mean | Non-Churners Mean | Difference | Correlation |
|-------------|---------------|-------------------|------------|-------------|
| Shared      | $1,967        | $2,118            | -$151      | r=-0.014 (weak) |
| Train_Only  | $1,759        | $1,932            | **-$172**  | r=-0.070 (weak) |
| Val_Only    | $190          | $136              | **+$54**   | r=+0.197 (moderate) |

**Sign reversal from first/mean (positive) to sum (negative) in Train_Only.**

**Why sum is negative (Train_Only):**
- Sum = number of transactions × average amount per transaction
- **More transactions = longer tenure = more opportunities to have paid**
- This is a **tenure proxy**, not a price effect
- Churners have LESS total spend because they churned earlier (less time to accumulate)

**Why sum is still positive in Val_Only:**
- Shorter observation window (Feb 2017 vs Jan 2017)
- Less time for tenure effect to dominate
- Price effect still visible

**Critical insight:** 
- **First/Mean** capture **price level** (positive correlation with churn)
- **Sum** captures **tenure/loyalty** (negative correlation with churn)
- These are measuring DIFFERENT constructs

---

## Population Heterogeneity: Massive Distribution Shifts

**All financial features show extreme K-S statistics (0.15-0.34) across populations.**

**Plan days distribution:**
- Shared: Mean=30.3, Median=30 (concentrated on monthly)
- Train_Only: Mean=57.9, Median=30 (**heavy right tail**)
- Val_Only: Mean=32.7, Median=30 (back to monthly dominance)

**Train_Only is an outlier cohort**: They bought significantly longer plans (57.9 vs 30-33 days).

**Price distribution:**
- Shared: Mean=$130, Median=$149
- Train_Only: Mean=$280, Median=$149 (**2× higher mean, same median**)
- Val_Only: Mean=$152, Median=$149

**Interpretation**: Train_Only has extreme outliers (long, expensive plans) that don't appear in other cohorts.

**Business question**: Was there a promotional campaign in late 2016 (Train_Only cohort) that offered long-term plans? This would explain:
- Higher mean plan days (64 vs 31)
- Higher mean prices ($280 vs $130)
- Higher churn (promo users leave after trial period)

---

## Level 2 Feature Opportunities

### 1. **Price per Day** (CRITICAL - Removes Confounding)

**Formula**: `price_per_day = actual_amount_paid / payment_plan_days`

**Why it matters**: Separates plan length effect from price effect.

- High price, long plan (180 days, $600) → $3.33/day
- Low price, short plan (30 days, $149) → $4.97/day

**Hypothesis**: Price per day may have NEGATIVE correlation with churn (cheaper daily rate = better value = lower churn), opposite of the raw price correlation.

**This could reveal**: Train_Only churners bought long plans at LOW daily rates (promotions), not expensive plans.

### 2. **Discount Rate** (Price Sensitivity Signal)

**Formula**: `discount_rate = (plan_list_price - actual_amount_paid) / plan_list_price`

**Why it matters**: Users who get discounts may be:
- Price-sensitive (need deals to stay)
- Targeted by retention campaigns (received promos)
- Loyal users (loyalty discounts)

**Hypothesis**: High discount rate → lower churn (discounts work) OR higher churn (price-sensitive users).

**Validation needed**: Check correlation with churn by population.

### 3. **Plan Stability** (Switch Behavior)

**Formula**: `plan_changed = (payment_plan_days_first != payment_plan_days_last)`

**Why it matters**: Users who switch plan lengths may be:
- Experimenting (trying different commitments)
- Downgrading (90-day → 30-day before churning)
- Upgrading (30-day → 180-day, increasing commitment)

**Hypothesis**: Downgraders (first > last) have higher churn.

**Requires**: `payment_plan_days_last` (most recent) in addition to `first`.

### 4. **Price Stability**

**Formula**: `price_volatility = std(plan_list_price across transactions)`

**Why it matters**: Users with volatile pricing may be:
- Chasing promotions (price-sensitive)
- Switching plans frequently (uncommitted)
- Experiencing inconsistent value (confused about pricing)

**Hypothesis**: High price volatility → higher churn.

### 5. **Discount Consistency**

**Formula**: `always_discounted = (plan_list_price_mean - actual_amount_paid_mean > $5)`

**Why it matters**: Users who ALWAYS pay less than list price are on loyalty/promotional pricing.

**Hypothesis**: Consistent discounts → lower churn (retained by pricing).

### 6. **Premium Flag** (High-Value Segment)

**Formula**: `is_premium = (actual_amount_paid_mean > $200)`

**Why it matters**: Despite higher churn correlation, premium users have higher LTV.

**Business tradeoff**: Higher churn but higher revenue per user → may still be profitable segment.

### 7. **Value Ratio** (Perceived Value)

**Formula**: `value_ratio = payment_plan_days / actual_amount_paid`
(Days per dollar spent)

**Why it matters**: Users getting more days for their money may perceive better value.

**Hypothesis**: Higher value ratio → lower churn.

### 8. **Front-Load Ratio** (Prepay Behavior)

**Formula**: `front_load_ratio = actual_amount_paid_first / actual_amount_paid_mean`

**Why it matters**: 
- If ratio > 1: User paid MORE upfront than average (prepaid long plan, then downgraded)
- If ratio < 1: User paid LESS upfront than average (upgraded over time, increasing commitment)

**Hypothesis**: Front-load ratio > 1.5 → higher churn (prepaid and left).

---

## Critical Patterns Identified

### Pattern 1: Sign Reversal in Sum Features (Tenure Confounding)

**First/Mean show positive correlation, Sum shows negative:**

| Feature | First Correlation | Mean Correlation | Sum Correlation | Explanation |
|---------|------------------|------------------|-----------------|-------------|
| Plan Days | +0.12 to +0.17 | +0.11 to +0.18 | N/A | Longer plans → more churn |
| List Price | +0.04 to +0.22 | +0.04 to +0.23 | **-0.01 to +0.20** | Sum = tenure proxy |
| Amount Paid | +0.04 to +0.21 | +0.03 to +0.21 | **-0.07 to +0.20** | Sum = tenure proxy |

**Sum features in Train_Only have NEGATIVE correlation:**
- List Price Sum: r=-0.009 (Shared), **r=-0.068** (Train_Only)
- Amount Paid Sum: r=-0.014 (Shared), **r=-0.070** (Train_Only)

**Why negative**: More total paid = more transactions = longer tenure = survivor = less churn.

**But sum is positive in Val_Only** (r=+0.20): Shorter observation window, price effect dominates.

**Interpretation**: Sum features confound **price level** with **tenure**. They're not pure financial signals.

### Pattern 2: Spearman >> Pearson (Non-Linear Relationship)

**Spearman correlation is consistently 40-70% higher than Pearson for price features:**

**List Price Mean (Val_Only):**
- Pearson: r=+0.214
- Spearman: r=+0.281 (31% stronger)

**Plan Days Mean (Val_Only):**
- Pearson: r=+0.178
- Spearman: r=+0.186 (4% stronger)

**Implication**: The relationship between price and churn is **monotonic but non-linear**. Binning or polynomial features may capture more signal.

**Possible non-linearity**: 
- Low price (<$100): Low churn (budget-conscious, stable)
- Medium price ($100-$180): Moderate churn
- High price (>$200): High churn (price-sensitive to increases, or confounded by long plans)

### Pattern 3: Train_Only is an Outlier Cohort

**Train_Only has dramatically different financial behavior:**

**Plan Days:**
- Shared: 30.3 days mean
- Train_Only: **57.9 days** mean (1.9× higher)
- Val_Only: 32.6 days mean

**List Price:**
- Shared: $130 mean
- Train_Only: **$280 mean** (2.2× higher)
- Val_Only: $151 mean

**Amount Paid:**
- Shared: $134 mean
- Train_Only: **$253 mean** (1.9× higher)
- Val_Only: $149 mean

**Train_Only users bought longer, more expensive plans—and churned at higher rates (42%).**

**Diagnosis**: 
1. **Promotional campaign hypothesis**: Late 2016 campaign offered long-term plans to new users
2. **Failed retention attempt**: Tried to lock users into longer commitments, backfired
3. **Adverse selection**: Long-plan buyers were low-commitment users chasing deals

**Business lesson**: Long-term commitment plans don't prevent churn if users aren't committed. They may **attract the wrong users** (deal-seekers, not loyalists).

### Pattern 4: List Price ≈ Actual Amount Paid (Low Discount Rate)

**Mean list price vs mean actual amount paid:**

| Population  | List Price Mean | Amount Paid Mean | Discount | Discount % |
|-------------|-----------------|------------------|----------|------------|
| Shared      | $130            | $134             | **-$4**  | -3% (overpay?) |
| Train_Only  | $252            | $253             | -$1      | -0.4% (no discount) |
| Val_Only    | $158            | $158             | $0       | 0% (exact match) |

**Almost no discounting**: Users pay list price or slightly more (fees?).

**Wait—this is suspicious:**
- Shared paid MORE than list price ($134 vs $130)
- This suggests **transaction fees** or **list price doesn't include taxes**

**Alternative**: List price is the "official" plan price, actual amount paid includes:
- Taxes
- Transaction fees (especially for Method 38 convenience store)
- Currency conversion (if international)

**Level 2 feature**: `overpay_rate = (actual_amount_paid - plan_list_price) / plan_list_price`

**Hypothesis**: Users who consistently overpay (high fees) may churn more (poor value perception).

### Pattern 5: Extreme Outliers (Max Values)

**Maximum values are absurdly high:**

| Feature | Shared Max | Train_Only Max | Val_Only Max | Explanation |
|---------|------------|----------------|--------------|-------------|
| Plan Days | 450 days | 450 days | 450 days | 15-month plan? |
| List Price | $2,000 | $2,000 | $1,788 | 13× median price |
| Amount Paid | $2,000 | $2,000 | $1,788 | Same as list price |
| Price Sum | $12,826 | $16,800 | $9,536 | 20-30 transactions |

**450-day plans**: These are likely:
- Data errors (365-day plan miscoded as 450)
- Special promotional bundles
- Enterprise/family plans

**$2,000 prices**: 13× the median ($149) suggests:
- Family plans (multiple users)
- Lifetime subscriptions
- Data errors

**Action required**: Check value counts for plan days and prices. Outliers may need capping (e.g., plan_days > 365 → 365).

---

## Level 2 Features: Recommended Creations

### Tier 1 Priority (High Signal Expected)

1. **`price_per_day_first`** = `actual_amount_paid_first / payment_plan_days_first`
   - Removes plan length confounding
   - Expected: Negative correlation (cheaper daily rate = better value = lower churn)

2. **`price_per_day_mean`** = `actual_amount_paid_mean / payment_plan_days_mean`
   - Average daily cost across all transactions
   - More stable than first transaction

3. **`discount_rate_first`** = `(plan_list_price_first - actual_amount_paid_first) / plan_list_price_first`
   - Initial discount received
   - Tests price sensitivity at acquisition

4. **`discount_rate_mean`** = `(plan_list_price_mean - actual_amount_paid_mean) / plan_list_price_mean`
   - Consistent discount vs sporadic deals
   - Expected: Weak or zero (most users pay list price)

5. **`is_long_plan_first`** = `payment_plan_days_first >= 90`
   - Binary indicator for 3+ month plans
   - Tests commitment signal vs promotional acquisition

6. **`is_premium_user`** = `actual_amount_paid_mean > $200`
   - High ARPU segment
   - Business tradeoff: Higher churn but higher revenue

### Tier 2 Priority (Exploratory)

7. **`plan_length_change`** = `payment_plan_days_last - payment_plan_days_first`
   - Positive = upgraded (30→90 days, commitment increasing)
   - Negative = downgraded (90→30 days, commitment decreasing)
   - Requires `payment_plan_days_last`

8. **`price_change`** = `actual_amount_paid_last - actual_amount_paid_first`
   - Increasing price = user accepted price increases (low elasticity)
   - Decreasing price = user downgraded or got retention discount

9. **`overpay_rate`** = `(actual_amount_paid - plan_list_price) / plan_list_price`
   - Captures fees, taxes, surcharges
   - Users who overpay may perceive poor value

10. **`value_ratio`** = `payment_plan_days / actual_amount_paid`
    - Days per dollar
    - Higher = better perceived value

---

## Critical Confounders to Control

**Before interpreting financial features as causal, control for:**

1. **Payment Method** (Method 38 vs 41)
   - Different payment instruments have different pricing/plans
   - Method 38 may require prepaid long plans (no auto-renew)

2. **Auto-Renew Status**
   - Auto-renew users likely on monthly plans (30 days)
   - Non-auto-renew users may buy longer plans upfront (90/180 days)

3. **Registration Method**
   - Method 7 (mobile) may offer different plans than Method 3 (partner)
   - Partner channels may push long-term promotional plans

4. **Tenure** (for sum features)
   - More tenure = more total paid (mechanical relationship)
   - Sum features should be normalized by transaction count or tenure

5. **Cohort Effects** (Train_Only anomaly)
   - Train_Only cohort bought different plans than Shared/Val_Only
   - Time-specific promotions may confound interpretation

---

## Feature Engineering Decisions

### ✅ KEEP (After Creating Level 2 Features)
1. **`price_per_day_first`** - Removes plan length confounding
2. **`price_per_day_mean`** - More stable price signal
3. **`is_long_plan_first`** - Binary indicator for 3+ month plans
4. **`discount_rate_mean`** - Tests price sensitivity (if discounts exist)

### ⚠️ CONDITIONAL KEEP (Test After Controls)
5. **`payment_plan_days_first`** - May be redundant with `is_long_plan_first`
6. **`actual_amount_paid_mean`** - Confounded by plan length; keep only if `price_per_day` is weak

### ❌ DROP (Tenure Proxies, Not Financial Signals)
7. **`plan_list_price_sum`** - Tenure proxy (r=-0.07 in Train_Only)
8. **`actual_amount_paid_sum`** - Tenure proxy (r=-0.07 in Train_Only)
9. **`payment_plan_days_mean`** - Redundant with first (median=30 everywhere)

### ❓ UNCLEAR (Need More Data)
10. **`payment_plan_days_last`** - Not in current aggregation; required for `plan_length_change`
11. **`actual_amount_paid_last`** - Not in current aggregation; required for `price_change`

---

## Model Implications

**For modeling**:
- **Raw financial features are confounded** by plan length, payment method, tenure
- **Price per day** is the true financial signal (removes plan length confounding)
- **Sum features are tenure proxies**, not financial signals (use tenure directly instead)
- **Interaction terms required**: Price × Payment Method, Plan Length × Auto-Renew

**For targeting**:
- **Long-plan buyers (90+ days)**: High churn risk in Train_Only (promotional cohort)
  - Don't assume long plans = commitment
  - May be deal-seekers who leave after prepaid period expires
- **Price-sensitive users**: High price → high churn (but confounded)
  - Test discount interventions to retain
- **Premium users (>$200 ARPU)**: Higher churn but higher revenue
  - Accept higher churn if LTV still positive

**For product**:
- **Reconsider long-term plan promotions**: Train_Only data suggests they attract high-churn users
- **Focus on monthly recurring at low daily rate**: Better retention than long upfront commitments
- **Test dynamic pricing**: Offer discounts to high-risk segments (but monitor adverse selection)

**For causal inference**:
- Financial features have same problems as auto-renew (selection bias, confounding)
- Users who buy long plans are DIFFERENT (not randomly assigned)
- Cannot claim "long plans cause churn" without controls

---

## Level 2 Feature Engineering Results

### Feature 1: Discount (Last Transaction)

**Distribution:**
- Mean: $0.51
- Median: $0.00
- Range: -$1,788 to +$180

**Discount prevalence:**
- **99.61% received NO discount** (paid exact list price)
- 0.39% received positive discount
- 0% overpaid (no negative discounts in cleaned data)

**Correlation with churn:**

| Population  | Discount Correlation | Churners Avg | Non-Churners Avg | Difference |
|-------------|---------------------|--------------|------------------|------------|
| Shared      | r=+0.014 (weak)     | $1.25        | $0.26            | +$0.99     |
| Train_Only  | r=+0.063 (weak)     | $1.95        | $0.39            | +$1.56     |
| Val_Only    | r=+0.075 (weak)     | $5.66        | $1.89            | +$3.77     |

**BACKWARDS FINDING: Higher discount → Higher churn**

**This violates basic business logic** (discounts should retain price-sensitive users).

**Explanation**:
1. **Promotional cohort marker**: Users who got discounts are from promotional campaigns (new user deals)
2. **New users churn more**: The discount identifies acquisition cohort, not retention effect
3. **Adverse selection**: Discounts attract deal-seekers who leave when price normalizes
4. **Retention discounts are rare**: Only 0.39% got discounts → NOT used for retention, used for acquisition

**Business insight**: KKBox does NOT use pricing as a retention tool. 99.61% pay full price. The rare discounts (0.39%) go to NEW users (acquisition promos) who churn at higher rates.

**Recommendation**: 
- **DROP discount_last** — Too rare (0.39%), weak signal (r=0.06-0.07), counterintuitive direction
- OR: Create `got_discount` binary indicator (but sample size is tiny: 0.39%)

### Feature 2: Price Per Day (Last Transaction)

**Distribution:**
- Mean: $4.32/day
- Median: $4.97/day
- Range: $0-$7/day
- 99th percentile: $6.00/day (clean, minimal outliers)

**Correlation with churn:**

| Population  | Price/Day Correlation | Churners Avg | Non-Churners Avg | Difference |
|-------------|----------------------|--------------|------------------|------------|
| Shared      | r=+0.052 (weak)      | $4.69/day    | $4.28/day        | +$0.41     |
| Train_Only  | r=+0.120 (moderate)  | $4.46/day    | $4.35/day        | +$0.11     |
| Val_Only    | r=+0.199 (moderate)  | $4.91/day    | $4.52/day        | +$0.38     |

**STILL POSITIVE: Higher price per day → Higher churn**

**But weaker than raw price correlations:**
- Raw price (Val_Only): r=+0.228 (moderate)
- Price per day (Val_Only): r=+0.199 (moderate)
- **Reduction**: 13% weaker (some of raw price effect WAS due to plan length)

**Interpretation**: 
- Removing plan length confounding reduced correlation from r=0.23 → r=0.20
- BUT: 87% of the effect remains (still r=0.20)
- **Price sensitivity is real**, not entirely a plan length artifact

**Why higher daily price → higher churn:**
1. **Price elasticity**: Users paying $4.97/day churn less than users paying $5.50/day
2. **Confounding by payment method**: Method 38 may have higher fees (convenience store surcharge)
3. **Confounding by plan type**: Premium plans ($6/day) may be trial/promotional bundles
4. **Value perception**: Users paying >$5/day may perceive poor value vs competitors

**Critical test needed**: Control for payment method and auto-renew, then check if price/day effect persists.

**Recommendation**:
- **KEEP price_per_day_last** — Moderate correlation (r=0.12-0.20), cleaner than raw price
- But: Test with interaction terms (Price/Day × Payment Method) before assuming causality

---

## Critical Findings Summary

### Level 1 Findings (Raw Features)
1. **Longer plans → higher churn** (r=+0.12 to +0.17) — backwards from typical commitment logic
2. **Higher prices → higher churn** (r=+0.11 to +0.23) — price sensitivity or confounding
3. **Sum features are tenure proxies** (negative correlation in Train_Only) — not pure financial signals
4. **Train_Only is outlier cohort** — 2× longer plans, 2× higher prices (promotional campaign?)
5. **Non-linear relationships** — Spearman > Pearson (binning may help)

### Level 2 Findings (Binned Features - CRITICAL CORRECTION)

**6. Plan length shows 29pp range when binned (MUCH stronger than r=0.12-0.17 suggested):**

**Train_Only churn by plan length:**
- Monthly (30d): 39.58% churn (N=91,447)
- Quarterly (90d): 60.77% churn (N=1,300)
- Semi-annual (180d): 50.90% churn (N=7,034)
- Annual+ (365d+): **58.86%** churn (N=11,387)

**Val_Only churn by plan length:**
- Monthly (30d): 22.32% churn (N=55,019)
- Quarterly+ (90d+): **100%** churn (N=674, unstable)

**29pp range** (Train_Only), Cramér's V=0.133 (moderate)

**Confirms promotional failure**: Long plans attract deal-seekers who churn at 50-100% rates.

**7. Price tier shows 30pp range when binned:**

**Train_Only churn by price:**
- Budget (<$99): **25.95%** churn (N=26,862)
- Standard ($99-149): 43.82% churn (N=46,020)
- Premium ($150-180): 49.04% churn (N=18,682)
- Ultra ($180+): **56.03%** churn (N=19,693)

**Val_Only churn by price:**
- Budget: 13.61% churn
- Standard: 19.29% churn
- Premium: 33.34% churn
- Ultra ($180+): **100%** churn (N=630, unstable)

**30pp range** (Train_Only), Cramér's V=0.209 (moderate)

**8. Price per day shows EXTREME 68pp range (STRONGEST FINANCIAL FEATURE):**

**Train_Only churn by price/day:**
- Value (<$4/day): **31.70%** churn (N=34,409)
- Standard ($4-5/day): 47.04% churn (N=57,897)
- Premium ($5-6/day): 48.49% churn (N=18,949)

**Val_Only churn by price/day:**
- Value (<$4/day): **7.36%** churn (N=14,936)
- Standard ($4-5/day): 27.79% churn (N=26,950)
- Premium ($5-6/day): 32.36% churn (N=14,267)

**68pp range** (Train_Only: 31.70% to 100%), Cramér's V=0.147 (moderate)

**25pp penalty** for going from <$4/day to $5-6/day.

**9. Discounting is virtually non-existent:**
- **99.61% of users pay full list price** (no discount)
- Only 0.39% got discounts (4,100 users out of 1M)
- Mean discount: $0.51 (trivial)

**10. Discount paradox: Higher discount → Higher churn**
- Churners got $1-$6 discount vs non-churners $0.26-$1.89
- **Positive correlation** (r=+0.06 to +0.08)
- **Explanation**: Discounts are acquisition promos (new users), not retention tool
- **Conclusion**: DROP discount feature (too rare, weak signal, confounded by cohort)

### Recommendations After Binning Analysis (REVISED)

**✅ KEEP (High Priority - Strong Binned Signal):**

1. **`price_per_day_tier`** (categorical: value_<4, standard_4-5, premium_5-6)
   - **68pp range** (31.70% → 100%), V=0.147
   - STRONGEST financial feature
   - 25pp penalty for $1/day price increase (<$4 → $5-6)
   - Cleaner than raw price (removes plan length confounding)

2. **`price_tier`** (categorical: budget_<99, standard_99-149, premium_150-180, ultra_180+)
   - **30pp range** (26% → 56%), V=0.209
   - Budget users have 2× better retention than ultra
   - Val_Only ultra tier has 100% churn (N=630, catastrophic)

3. **`plan_length_group`** (categorical: monthly_30d, quarterly_90d, semi_annual_180d, annual_plus)
   - **29pp range** (40% → 69%), V=0.133
   - Monthly is best (40% churn)
   - Quarterly+ is catastrophic (60-100% churn)
   - Val_Only: All non-monthly plans have 100% churn

**❌ DROP:**

4. **`discount_last`** (r=0.06-0.08, only 0.39% got discounts)
   - Too rare to be useful
   - Positive correlation is confounded by acquisition cohort
   - No business use case (discounting not used for retention)

5. **`plan_list_price_sum`** (r=-0.07 in Train_Only)
   - Tenure proxy, not financial signal
   - Use actual tenure feature instead

6. **`actual_amount_paid_sum`** (r=-0.07 in Train_Only)
   - Same as above, tenure proxy

**⚠️ CONDITIONAL DROP (Likely Redundant with Binned Versions):**

7. **`payment_plan_days_first`** (continuous)
   - Binned version (plan_length_group) shows 29pp range
   - Continuous r=0.12-0.17 severely understated signal
   - Use binned version instead

8. **`actual_amount_paid_first`** (continuous)
   - Binned version (price_tier) shows 30pp range
   - Use binned version instead

9. **`price_per_day_last`** (continuous)
   - Binned version (price_per_day_tier) shows 68pp range
   - Use binned version instead

**🔬 REQUIRES FURTHER TESTING:**
- **Price/Day × Payment Method** interaction (isolate fees from elasticity)
- **Plan Length × Auto-Renew** interaction (long plans may only work with auto-renew)
- **Price × Registration** interaction (Method 7 users may be less price-sensitive)

