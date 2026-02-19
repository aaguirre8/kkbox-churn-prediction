# KKBox Churn Prediction - Data Dictionary

## Dataset Overview

**Total Records**: 931,593 users (after data cleaning)
**Observation Period**: January 2017 (Train), February 2017 (Validation)
**Target**: Binary churn (1 = churned within 30 days of membership expiration, 0 = renewed)

---

## Dataset Splits

### Population Segmentation (for analysis)
- **`population`**: User cohort
  - `Shared`: Users in both train and validation windows (N=764,183, 82%)
  - `Train_Only`: Users only in train window (N=111,257, 12%)
  - `Val_Only`: Users only in validation window (N=56,153, 6%)

### Train/Validation Split (for modeling)
**Split by cutoff date, NOT random sampling:**
- **Train**: `cutoff_date == '2017-01-31'` → Includes Shared + Train_Only (N=875,440)
- **Validation**: `cutoff_date == '2017-02-28'` → Includes Shared + Val_Only (N=820,336)
- **Note**: Shared users appear in BOTH splits (different time observations)

---

## Core Columns

### Identity
- **`msno`**: User ID (unique identifier, string)

### Target
- **`is_churn`**: Churn label (1 = churned, 0 = renewed, binary)

### Temporal Reference
- **`cutoff_date`**: Observation cutoff (2017-01-31 for train, 2017-02-28 for validation, datetime)
  - **USE THIS TO SPLIT TRAIN/VALIDATION**

---

## Raw Features (Original, mostly to DROP)

### Demographics (Raw)
- **`city`**: City code (1-22, string) → DROP, use `is_city_1`
- **`bd`**: Birth year/age (0-950, corrupted) → DROP, use `age_group`, `age_missing`
- **`gender`**: Gender (male/female/nan, string) → DROP, use `gender_missing`
- **`registered_via`**: Registration method ID (3/4/7/9/13, string) → DROP, use registration features

### Financial (Raw)
- **`payment_plan_days_first`**: Plan length of most recent transaction (days, int) → DROP, use `plan_length_group`
- **`payment_plan_days_mean`**: Average plan length (days, float) → DROP (redundant)
- **`payment_plan_days_sum`**: Total plan days (days, int) → DROP (tenure proxy)
- **`plan_list_price_first`**: List price of most recent transaction ($, int) → DROP, use `price_tier`
- **`plan_list_price_mean`**: Average list price ($, float) → DROP (redundant)
- **`plan_list_price_sum`**: Total list price ($, int) → DROP (tenure proxy)
- **`actual_amount_paid_first`**: Actual amount paid most recent ($, int) → DROP, use `price_tier` or `price_per_day_tier`
- **`actual_amount_paid_mean`**: Average actual amount paid ($, float) → DROP (redundant)
- **`actual_amount_paid_sum`**: Total actual amount paid ($, int) → DROP (tenure proxy)
- **`discount_last`**: List price - actual paid last transaction ($, float) → DROP (0.39% prevalence)
- **`price_per_day_last`**: Daily cost of last transaction ($/day, float) → DROP, use `price_per_day_tier`

### Temporal (Raw)
- **`transaction_date_max`**: Date of most recent transaction (datetime) → DROP (used to create recency)
- **`membership_expire_date_max`**: Contract expiration date (datetime) → DROP (used to create expiration)
- **`registration_init_time`**: Account creation date (datetime) → DROP (used to create tenure)
- **`lifetime_tenure_days`**: Days since registration (int) → DROP, use `tenure_group`
- **`days_since_last_transaction`**: Days since last transaction (int) → DROP, use `recency_group`
- **`days_to_expiration`**: Days until contract expires (int, can be negative) → DROP, use `expiration_group`
- **`expiry_transact_interval`**: Days between last transaction and expiration (int) → DROP (redundant)

### Behavioral (Raw)
- **`payment_method_id_first`**: Payment method of most recent transaction (32/33/34/36/37/38/39/40/41, string) → DROP, use payment method features
- **`is_cancel_sum`**: Count of cancelations (int) → DROP, use `cancel_group`

### Behavioral (Keep as-is)
- **`is_auto_renew_first`**: Auto-renew status at most recent transaction (0/1, binary) → **KEEP** (31pp gap, φ=0.311)

---

## Engineered Features (KEEP for modeling)

### Demographics (4 features)
- **`age_group`**: Age bins (10-18, 18-25, 25-35, 35-45, 45-55, 55+, categorical) → **KEEP** (15pp range)
- **`age_missing`**: Age not provided (0/1, binary) → **KEEP** (11pp gap, protective effect)
- **`gender_missing`**: Gender not provided (0/1, binary) → **KEEP** (11pp gap, protective effect)
- **`is_city_1`**: User in City 1 (Taipei) (0/1, binary) → **KEEP** (10pp gap, protective effect)

### Demographics (DROP, redundant)
- **`city_tier`**: City grouped by size (tier_1/tier_2/tier_3, categorical) → DROP (redundant with `is_city_1`)

### Registration (3 features)
- **`is_method_7`**: Registered via Method 7 (mobile) (0/1, binary) → **KEEP** (23pp gap, highly protective)
- **`registration_tier`**: Registration method tier (tier_1/tier_2/tier_3, categorical) → **KEEP** (35pp range, V=0.239)
- **`registration_ordinal`**: Registration method ordinal (0-4, ordinal) → **KEEP** (monotonic encoding)

### Payment Method (3 features)
- **`is_method_41`**: Payment via Method 41 (credit card) (0/1, binary) → **KEEP** (28pp gap, highly protective)
- **`payment_method_tier`**: Payment method tier (tier_1/tier_2/tier_3/tier_4, categorical) → **KEEP** (33pp range, V=0.270)
- **`payment_method_ordinal`**: Payment method ordinal (0-3, ordinal) → **KEEP** (monotonic encoding)

### Financial (3 features, all binned)
- **`plan_length_group`**: Plan duration bins (monthly_30d, bi_monthly_60d, quarterly_90d, semi_annual_180d, annual_plus, categorical) → **KEEP** (29pp range, V=0.133)
- **`price_tier`**: Price bins (budget_<99, standard_99-149, premium_150-180, ultra_180+, categorical) → **KEEP** (30pp range, V=0.209)
- **`price_per_day_tier`**: Daily cost bins (value_<4, standard_4-5, premium_5-6, categorical) → **KEEP** (68pp range, V=0.147, STRONGEST)

### Temporal (3 features, all binned)
- **`tenure_group`**: Lifetime tenure bins (0-1mo, 1-3mo, 3-6mo, 6-12mo, 1-2yr, 2-3yr, 3-5yr, 5-10yr, 10yr+, categorical) → **KEEP** (16pp range, V=0.065)
- **`recency_group`**: Days since last transaction bins (active_0-30d, cooling_31-60d, dormant_60d+, categorical) → **KEEP** (34pp range, V=0.177)
- **`expiration_group`**: Days to expiration bins (expired, 0-30d, 30-60d, 60-90d, 90d+, categorical) → **KEEP** (55pp range, V=0.224, SECOND STRONGEST)

### Behavioral (1 feature, binned)
- **`cancel_group`**: Cancelation count bins (0_cancels, 1_cancel, 2+_cancels, categorical) → **KEEP** (22pp range, V=0.104)

---

## Final Feature Set for Modeling

### Core (2 features)
1. `msno` (ID, drop before training)
2. `is_churn` (target)

### Behavioral (4 features)
3. `is_auto_renew_first` (binary, 31pp gap)
4. `is_method_41` (binary, 28pp gap)
5. `payment_method_tier` (4 categories, 33pp range)
6. `cancel_group` (3 categories, 22pp range)

### Financial (3 features, all binned)
7. `price_per_day_tier` (3 categories, 68pp range) ← STRONGEST
8. `price_tier` (4 categories, 30pp range)
9. `plan_length_group` (5 categories, 29pp range)

### Temporal (3 features, all binned)
10. `expiration_group` (5 categories, 55pp range) ← SECOND STRONGEST
11. `recency_group` (3 categories, 34pp range)
12. `tenure_group` (9 categories, 16pp range)

### Registration (3 features)
13. `is_method_7` (binary, 23pp gap)
14. `registration_tier` (3 categories, 35pp range)
15. `registration_ordinal` (ordinal 0-4)

### Demographics (4 features)
16. `age_group` (6 categories, 15pp range)
17. `age_missing` (binary, 11pp gap)
18. `gender_missing` (binary, 11pp gap)
19. `is_city_1` (binary, 10pp gap)

**Total: 18 features** (17 predictors + 1 target)

**All features have 10+pp churn range or φ/V > 0.10**

---

## Data Splitting Instructions

### For Feature Engineering
Use **Train_Only** (N=111,257) to define:
- Bin boundaries (quartiles, business thresholds)
- Ordinal encodings (based on churn rate)
- Category groupings (tier definitions)

**Never use Val_Only for feature engineering decisions** (data leakage).

### For Model Training
```
# Train set
df_train = df[df['cutoff_date'] == '2017-01-31']  # N=875,440

# Validation set
df_val = df[df['cutoff_date'] == '2017-02-28']  # N=820,336
```

**Note**: Shared users (N=764,183) appear in BOTH sets as separate observations. This is correct—each observation is a (user, time) pair.

### For Model Evaluation
- Train on `df_train`, predict on `df_val`
- Evaluate metrics on full `df_val` (includes Shared + Val_Only)
- Optionally: Stratified metrics by population (`Shared` vs `Val_Only`) to detect distribution shift

---

## Critical Data Quality Notes

1. **Shared users are NOT duplicates**: Each row is a unique (user, time) observation
2. **Population is for analysis only**: Do NOT use `population` as a model feature (it's derived from train/val split)
3. **Cutoff date creates temporal validation**: No data leakage (all features computed using data ≤ cutoff)
4. **Binned features replace continuous**: Drop all raw continuous versions to avoid multicollinearity
5. **Val_Only has extreme churn**: Long plans (90d+), high prices ($180+) have 95-100% churn in Val_Only (promotional failure)

---

## Feature Importance Rankings (Train_Only Churn Range)

1. **Price Per Day Tier**: 68pp (31.70% → 100%)
2. **Days to Expiration Group**: 55pp (40.15% → 95.60%)
3. **Recency Group**: 34pp (38.09% → 71.79%)
4. **Registration Tier**: 35pp
5. **Payment Method Tier**: 33pp
6. **Auto-Renew**: 31pp
7. **Price Tier**: 30pp
8. **Plan Length Group**: 29pp
9. **Payment Method 41**: 28pp
10. **Registration Method 7**: 23pp
11. **Cancelation Group**: 22pp
12. **Tenure Group**: 16pp
13. **Age Group**: 15pp
14. **Age Missing**: 11pp
15. **Gender Missing**: 11pp
16. **City 1**: 10pp

**All features 10+pp range** (actionable signal).

