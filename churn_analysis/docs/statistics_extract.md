Here is the concatenated output from all 10 documents.

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`age_missing` (Binary):** This feature is a **positive signal** of tenure and loyalty. Users who do not provide their age are likely **long-tenure survivors** who joined when demographic collection was optional.
* **`age_group` (Categorical):** This feature captures the story of user life stage.
    * **Teenagers (10-18):** This group represents high-risk experimenters. They are price-sensitive, have more alternatives, and less commitment to the service.
    * **Established users (46-55):** This group represents stable, loyal customers with established preferences and lower churn inertia.

## 2. Core Business Conclusions

* The initial analysis was wrong: **Younger users churn at 3x the rate of older users**, not the other way around. The raw data was contaminated, which completely inverted the relationship.
* **Missing age data is protective**, not a red flag. Users who *don't* provide their age churn **11 percentage points less** than users who do.
* The highest-risk segment for churn is **Teenagers (10-18 years old)**.
* The most loyal, lowest-risk segment is **Established users (46-55 years old)**.
* **Retention Opportunity:** Target the 10-25 age group with discounts, family plans, or engagement campaigns.
* **Acquisition Opportunity:** Focus acquisition efforts on the 26-45 age segment, which will have a lower acquisition cost due to better natural retention.

## 3. Top-Line Metrics & KPIs

* **Data Corruption:** 60% of the age data is corrupted (mostly placeholder "0" values).
* **Missing Age Churn Gap:** Users with missing age data have an 11 percentage point *lower* churn rate.
* **Highest Churn Group:** Teenagers (10-18) have a **22% churn rate**.
* **Lowest Churn Group:** Established users (46-55) have a **7% churn rate**.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`is_auto_renew` (Binary):** This is the **strongest association with churn in the entire dataset**, even stronger than payment method.
* **`is_auto_renew` (Binary):** This feature is a **proxy for user commitment**. Users who enable it are protected from forgetting, face zero friction, and must actively cancel to leave (inertia effect).
* **`is_auto_renew` (Binary):** This feature is **tightly coupled with payment method**.
    * **Method 41 (credit card)** users typically have auto-renew ON.
    * **Method 38 (convenience store)** users *cannot* have auto-renew, as you cannot auto-charge a cash payment.
* **`is_auto_renew` (Binary):** A user with a credit card who *manually* disables auto-renew is signaling a high intent to leave.
* **Combined Risk Profile (Highest Risk):** Auto-renew OFF, Payment Method 38 (convenience store), Registration Methods 3/4 (partner channels), and Young (10-18).
* **Combined Risk Profile (Lowest Risk):** Auto-renew ON, Payment Method 41 (credit card), Registration Method 7 (mobile app), City 1, and Mid-age (36-45).

## 2. Core Business Conclusions

* **Passive churn is the primary churn mechanism.** Users without auto-renew are not actively canceling; they are likely forgetting or choosing not to renew manually.
* **There is a 37.3 percentage point churn gap** between users with auto-renew ON vs. OFF, the largest gap of any feature.
* **There is a "ticking time bomb" in new user acquisition.** Newer cohorts have a 43-44% auto-renew adoption rate, compared to 93% for long-tenure (surviving) users. This shift will dramatically increase future churn.
* **The "Shared" (long-tenure) population has low churn *because* of survivorship bias.** 93% of these users have auto-renew ON; the ones who didn't have already churned and are not in this group.
* **Auto-renew OFF users are the highest priority retention segment**, with a 44-60% churn rate.
* A key business metric for acquisition should be the **% of new users who enable auto-renew at signup**.

## 3. Top-Line Metrics & KPIs

* **Churn Rate (Val_Only):**
    * Auto-Renew **OFF**: 44.56% churn
    * Auto-Renew **ON**: 7.29% churn
* **Churn Multiplier:** Users with auto-renew OFF churn at **6.1x the rate** of users with auto-renew ON (Val_Only).
* **Churn Gap:** **37.3 percentage point (pp)** gap in churn, the largest of any feature.
* **Association Strength:** Auto-renew is **36% stronger** as a predictor than the next best feature (Payment Method).
* **Odds Ratio:** In the Val_Only set, the odds of churn are **10.2x higher** when auto-renew is OFF.
* **Adoption Rate Shift:**
    * Long-tenure ("Shared") users: **93% auto-renew ON**
    * Newer ("Train/Val") users: **43-44% auto-renew ON**
* **Segment Risk:** There is a **35-40x churn difference** between the lowest-risk and highest-risk user segments.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`cancel_group` (Binned):** This feature tells a story of active disengagement. Each additional cancelation adds approximately 10 percentage points to a user's churn risk.
* **`cancel_group` (Binned):** This feature reveals a "sign reversal" due to survivorship bias.
    * **Newer Users:** Cancelations are a strong behavioral signal of churn risk.
    * **Long-Tenure ("Shared") Users:** Users who canceled in the past but are still members are "battle-tested loyalists." They have had opportunities to leave but chose to stay, making them *more* loyal, not less.
* **`cancelations_sum` (Count):** This is a signal of "active churn" (user-initiated) rather than "passive churn" (payment failure or abandonment).
* **`cancelations_sum` (Count):** The feature is sparse; more than 75% of all users have never canceled a transaction.

## 2. Core Business Conclusions

* **Passive churn dominates.** Only 5-10% of churn is "active" (a user-initiated cancelation). The vast majority (90-95%) is "passive," such as payment failures or users simply forgetting to renew.
* **The linear correlation metric was misleading.** The true signal was hidden until the feature was binned, which revealed a 22 percentage point churn gap.
* **Cancelations are a rare event.** The signal captures a small but important segment of "active churners."
* **The feature's meaning is population-dependent.** A model trained on long-tenure users (Shared) will learn that cancelations are *good* (a sign of loyalty), while a model trained on new users (Train/Val) will learn they are *bad* (a sign of churn).

## 3. Top-Line Metrics & KPIs

* **Churn by Cancelation Count (Train_Only):**
    * 0 cancels: **40.57% churn**
    * 1 cancel: **44.83% churn**
    * 2+ cancels: **62.24% churn**
* **Key Churn Gap:** There is a **22 percentage point range** in churn risk between users with 0 cancels (40.57%) and 2+ cancels (62.24%).
* **Churn Type Breakdown:**
    * **Active Churn (User-Initiated Cancel):** 5-10% of total churn
    * **Passive Churn (Abandonment/Payment Failure):** 90-95% of total churn
* **Feature Sparsity:**
    * **>75%** of all users have 0 cancelations (Median = 0).
    * **98.9%** of users in the "Val_Only" cohort have 0 cancelations.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`is_city_1` (Binary):** This feature captures a major market dynamic, not a minor geographic difference. It tells a story of a binary split: **"City 1 vs. Everyone Else"**.
* **`is_city_1` (Binary):** City 1 is likely the capital (Taipei). Users there benefit from better service, stronger brand presence, and network effects, leading to superior retention.
* **`city_missing` (Binary):** Missing city data (which affects 12% of long-tenure users) is not a data quality problem. It likely follows the same pattern as other missing demographics: these users are **long-tenure, loyal survivors**.
* **Original `city` (Categorical):** Granular city categories (21 levels) are not useful. All the meaningful signal is captured by the simple `is_city_1` binary feature.

## 2. Core Business Conclusions

* **City 1 dominates the user base** and is the core of the market.
* There is a **"churn penalty" for geographic expansion**. Users acquired outside of City 1 have a 1.7x to 2.5x higher churn risk.
* **Location matters *more* for early retention** (new users) and *less* for long-term loyalty (survivors).
* **The LTV of a City 1 user is significantly higher**. More acquisition budget should be allocated to City 1, or pricing/offers should be adjusted for non-City-1 users to compensate for their higher churn risk.
* Retention strategies should focus on the **non-City-1 user segment**, where churn risk is 8-10 percentage points higher.
* Do not over-segment non-City-1 users; the data shows they all cluster together with similar high churn rates.

## 3. Top-Line Metrics & KPIs

* **Market Concentration:** City 1 accounts for **45.71%** of all users.
* **Key Churn Gap (Train_Only):** A **10.08 percentage point (pp)** gap exists between City 1 (36.37% churn) and Other Cities (46.46% churn).
* **Key Churn Gap (Val_Only):** An **8.45 percentage point (pp)** gap exists between City 1 (18.43% churn) and Other Cities (26.88% churn).
* **Retention Advantage:** City 1 users have **28% to 46% better retention** in newer user cohorts.
* **Data Missingness:** 12% of long-tenure ("Shared") users are missing city data.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`Price Per Day` (Binned):** This is the **strongest feature** in the set. It reveals a clear price elasticity gradient: every $1/day price increase results in a 15-20 percentage point increase in churn.
* **`Days to Expiration` (Binned):** This feature captured a "90-day catastrophe." Users with 90+ days left until expiration are not safe; they are a 100% churn risk. This is the signal of a failed promotional campaign for long-term plans.
* **`Recency` (Binned):** This feature reveals a "31-60 day danger zone." The highest churn risk (71.79%) is not from long-dormant users, but from "cooling" users who were active 1-2 months ago. This defines the critical intervention window.
* **`Tenure` (Binned):** The relationship is non-monotonic (U-shaped). It shows a "new user spike" where users in their first month have the highest churn, followed by stabilization, a "fatigue uptick" at 2-3 years, and finally long-term loyalty.
* **`Plan Length` (Binned):** This feature shows a clear hierarchy. Monthly plans have 2x better retention than quarterly, semi-annual, or annual plans, which attract deal-seekers, not loyal users.
* **`Cancelations` (Binned):** This feature shows a clear gradient where each additional cancelation adds ~10 percentage points to a user's churn risk.

## 2. Core Business Conclusions

* The initial analysis, which relied on linear correlation, was **completely wrong**. It "SEVERELY underestimated" the predictive power of all continuous features.
* Features previously labeled "weak" or "useless" (like `Tenure`) are actually strong-to-moderate predictors when binned.
* Binned financial (`Price Per Day`) and temporal (`Days to Expiration`) features are **stronger predictors** than the top behavioral features like `auto-renew`.
* **Stop selling annual plans.** A promotional campaign for long-term, high-price plans in late 2016/early 2017 was a **"FAILED BUSINESS EXPERIMENT"** that resulted in 95-100% churn in that cohort.
* Long-term commitment plans backfire; the business should **stick to monthly plans**.
* The critical retention period for new users is **Month 1**, which sees 15 percentage points higher churn than the baseline.
* The critical intervention window for disengaged users is at **30-45 days of inactivity**, *before* they hit the 31-60 day "danger zone."
* Pricing has a massive impact: pricing plans **below $4/day** provides a 20-25 percentage point retention benefit.

## 3. Top-Line Metrics & KPIs

* **Strongest Feature:** `Price Per Day` (Binned) has a **68 percentage point (pp)** churn range.
* **Second Strongest:** `Days to Expiration` (Binned) has a **55 pp** churn range.
* **Failed Campaign Churn:** Users with 90+ days to expiration had a **96% (Train) to 100% (Val)** churn rate.
* **Recency Danger Zone:** Users in the 31-60 day recency bracket have a **71.79% churn rate** (+34 pp vs. active users).
* **New User Churn:** Users with 0-1 month of tenure have a **54.87% churn rate** (+15 pp vs. baseline).
* **Price Elasticity:** Moving from a <$4/day plan to a $4-5/day plan *increases churn by 15-20 pp*.
* **Plan Length Churn:**
    * Monthly Plans: **39.58% churn**
    * Quarterly Plans: **60.77% churn** (+21 pp vs. monthly)
* **Cancelation Risk:** Users with 2+ cancelations have a **62.24% churn rate** (+22 pp vs. users with 0 cancels).

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`price_per_day_tier` (Binned):** This is the **strongest financial feature**. It reveals a clear price elasticity: users on "Value" plans (<$4/day) are significantly more loyal than users on "Premium" plans ($5-6/day).
* **`plan_length_group` (Binned):** This feature tells a story of "commitment backfire."
    * **Monthly plans (30d)** are associated with the best retention.
    * **Long plans (90d, 180d, 365d)** are associated with catastrophic churn. This signals they are "promotional plans" that attract "deal-seekers" who prepay and then leave, not committed users.
* **`price_tier` (Binned):** This shows that "Budget" users (<$99) have **2x better retention** than "Ultra" users ($180+). This is the opposite of typical business logic where premium users are more engaged.
* **`discount_last` (Amount):** This feature is counter-intuitive: a higher discount correlates with *higher* churn. This is because discounts are not used for retention; they are rare (0.39% of users) and act as a marker for high-churn *acquisition cohorts*.
* **`Sum` features (e.g., `actual_amount_paid_sum`):** These are **tenure proxies**, not financial signals. They measure how *long* a user has stayed (and thus paid more in total), not their price sensitivity.

## 2. Core Business Conclusions

* **Longer plans and higher prices lead to higher churn.** This is the opposite of expected subscription logic (commitment = retention).
* **Long-term promotional plans are a failed strategy.** The data shows they attract high-churn users who leave at rates of 60-100% after the plan expires.
* **The "Train_Only" cohort is an outlier** that likely represents a failed promotional campaign in late 2016, which offered long, expensive plans and resulted in high churn.
* **Price sensitivity is a major churn driver.** Users paying more, either in total or per day, churn at a much higher rate.
* **Discounting is not used as a retention tool.** 99.61% of users pay the full list price. The tiny fraction who receive discounts are new users who churn more.
* **The "Ultra" price tier ($180+) is a failed segment**, showing 100% churn in the most recent cohort (Val_Only).

## 3. Top-Line Metrics & KPIs

* **`price_per_day_tier` Churn Gap:** A **68 percentage point (pp)** range, the strongest of any financial feature.
* **Price Per Day Churn (Val_Only):**
    * "Value" users (<$4/day): **7.36% churn**
    * "Premium" users ($5-6/day): **32.36% churn**
* **`price_tier` Churn Gap:** A **30 pp** range.
* **Price Tier Churn (Train_Only):**
    * "Budget" users (<$99): **25.95% churn**
    * "Ultra" users ($180+): **56.03% churn**
* **`plan_length_group` Churn Gap:** A **29 pp** range.
* **Plan Length Churn (Train_Only):**
    * Monthly (30d) plan: **39.58% churn**
    * Quarterly (90d) plan: **60.77% churn**
* **Catastrophic Churn Segments (Val_Only):**
    * All non-monthly plans (90d+): **100% churn**
    * "Ultra" price tier ($180+): **100% churn**
* **Discount Prevalence:**
    * **99.61%** of users received **NO discount**.
    * **0.39%** of users received a discount.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`gender_missing` (Binary):** This feature is a **strong protective signal** and a **positive loyalty signal**. It does not represent a data quality problem.
* **`gender_missing` (Binary):** This feature identifies **long-tenure, loyal survivors** who likely signed up years ago (2004-2015 era) when demographic collection was optional.
* **Original `gender` (Categorical):** This feature (male vs. female) provides **zero predictive or business value**. The feature's statistical association is driven *entirely* by the "missingness" signal, not by any behavioral difference between male and female users.

## 2. Core Business Conclusions

* **Gender (male vs. female) has virtually zero predictive power** and provides no actionable insight for segmentation.
* **The *real* signal is missingness.** Users who *don't* provide their gender churn **11 percentage points less** than users who do.
* Missing demographics should be treated as a **positive loyalty signal**, identifying the most stable customers.
* Any retention campaign targeting "males" vs. "females" would be a **waste of segmentation effort**.
* The analysis is a textbook example of **statistical significance without business relevance**; a large sample size showed a tiny 1.18pp difference as "significant," but it is not business-relevant.
* While both `age` and `gender` show a protective signal for missingness, `age` still provides a useful signal (younger users churn more), whereas `gender` provides no signal at all.

## 3. Top-Line Metrics & KPIs

* **Male vs. Female Churn Gap:** **Less than 1.2 percentage points** across all populations (negligible).
* **Missing Gender Churn Gap (Val_Only):** Users with missing gender have an **11.23 percentage point (pp) lower** churn rate.
* **Missing Gender Churn Gap (Train_Only):** Users with missing gender have an **10.84 percentage point (pp) lower** churn rate.
* **Data Missingness:** **60%** of all users have no gender recorded.
* **Signal Source:** **~99%** of the feature's predictive signal comes from the "Missing vs. Provided" split, while only **~1%** comes from the "Male vs. Female" split.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`is_method_41` (Binary):** This feature has the **strongest protective effect** of any feature analyzed. It is the dominant payment method (56% of all users) and is the primary churn driver.
* **`is_method_41` (Binary):** This feature tells the story of **frictionless recurring billing**. It likely represents credit card auto-renew, which benefits from a "set-and-forget" mentality, higher user income/commitment, and protection from manual renewal failures.
* **`payment_method_tier` (Categorical):** This feature reveals a clear 4-tier hierarchy of churn risk, with a **53 percentage point spread** between the best (Tier 1) and worst (Tier 4) methods.
* **`is_method_38` (Binary):** This is the "high-volume, high-churn problem." It is the second-largest payment method (~24% of new users) but suffers from 43-58% churn. It likely represents **high-friction manual payments** (convenience store, prepaid cards).
* **`is_method_32` (Binary):** This feature is a **"catastrophic churn failure."** It represents a failed promotional payment method that resulted in **100% churn** in the most recent cohort. Users on this method paid once and never renewed.
* **`is_legacy_payment` (Binary):** Methods 33, 34, and 37 are **deprecated legacy payment methods** with near-perfect retention (99.6-99.9% retention). This is a signal of **survivorship bias**; these are the oldest, most loyal customers, not a sign that the methods themselves are superior.

## 2. Core Business Conclusions

* **Payment method is a fundamental churn driver**, not just a transaction detail. The LTV of a Method 41 user is up to 13x higher than a Method 38 user.
* **The #1 business opportunity is to convert Method 38 users (manual/high-friction) to Method 41 (auto-renew/low-friction).** This single action could prevent ~4,000 churns per 10,000 users.
* **Promotional payment methods (like Method 32) are dangerous.** They can have catastrophic churn (up to 100%) if they fail to convert users to a sustainable, recurring payment instrument.
* **Acquisition channels should be prioritized based on the payment method they drive.** Channels that drive Method 41 signups are 13x more valuable than those driving Method 38.
* A clear **lowest-risk segment** has been identified: Payment Method 41, Registration Method 7 (mobile app), City 1, and Mid-age (36-45). This group's churn is <2% (Val_Only).
* A clear **highest-risk segment** has been identified: Payment Method 38/32, Registration Methods 3/4 (partner channels), Non-City-1, and Young (10-18). This group's churn is 70-80% (Train_Only).

## 3. Top-Line Metrics & KPIs

* **Key Churn Gap (Val_Only):** A **29.17 percentage point (pp)** advantage for Method 41 (3.18% churn) vs. Other Methods (32.35% churn).
* **Key Churn Gap (Train_Only):** A **27.53 percentage point (pp)** advantage for Method 41 (25.37% churn) vs. Other Methods (52.90% churn).
* **Overall Churn Range:** A **53-point spread** in churn rates between the best (Method 41 @ 25.37%) and worst (Method 35 @ 78.39%) methods.
* **Method 41 Retention:** Users have **10x better retention** than other methods (Val_Only).
* **Method 38 (High-Risk) Churn:** 43.09% (Val_Only) to 57.70% (Train_Only).
* **Method 32 (Failed Promo) Churn:** **100%** (Val_Only).
* **Legacy Method (34) Retention:** **99.96% retention** (Shared) due to survivorship bias.
* **Market Dominance:** Method 41 accounts for **56.01%** of all users.
* **High-Risk Segment Size:** Method 38 accounts for **~24%** of newer users.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`is_method_7` (Binary):** This feature has the **strongest protective effect of any demographic feature**. It represents the dominant, high-quality acquisition channel (47% of all users).
* **`is_method_7` (Binary):** This feature tells the story of **high-intent, self-selected users**. It likely represents direct mobile app signups (iOS/Android). These users actively searched for the service and downloaded the app, signaling commitment.
* **`registration_tier` (Categorical):** This feature reveals a clear hierarchy of user quality.
    * **Tier 1 (Method 7):** High-intent mobile users with the best retention.
    * **Tier 2 (Methods 9, 3):** Web browser and partner/promotional signups with significantly higher churn.
    * **Tier 3 (Method 4):** Lowest quality partner/bundled-offer users.
* **`is_method_13` (Binary):** This is an unstable outlier with a tiny sample size and extreme churn variability. It likely represents a failed promotional campaign or a deprecated channel.
* **`registration_missing` (Binary):** This feature (12% of users) likely follows the same pattern as other missing demographics: it identifies **long-tenure, loyal survivors**.

## 2. Core Business Conclusions

* **Acquisition channel is a primary driver of LTV.** A user's registration method matters more for early retention than their age, gender, or city.
* **The LTV of a Method 7 user is 6x higher** than users from other channels. Every $1 spent acquiring a Method 7 user is worth $6 spent elsewhere.
* **Acquisition spend must be re-allocated.** Budget should be shifted *toward* Method 7 (mobile app installs) and *away* from Methods 3, 4, and 9 (partner/web channels).
* **The business strategy should be mobile-first.** The dominance and high quality of Method 7 users suggest the mobile app experience is critical to success.
* **The web (Method 9) and partner (Methods 3, 4) onboarding flows are broken** and are delivering low-quality users who churn at 2-6x the rate of mobile users.
* **Acquisition and retention strategies must be built around risk profiles.**
    * **Lowest-Risk Segment:** Mid-age, missing demographics, City 1, and Method 7 (Expected Churn: <5%).
    * **Highest-Risk Segment:** Young, provided demographics, Non-City-1, and Methods 3/4 (Expected Churn: 40-60%).

## 3. Top-Line Metrics & KPIs

* **Key Churn Gap (Val_Only):** A **26.22 percentage point (pp)** advantage for Method 7 (4.19% churn) vs. Other Methods (30.42% churn).
* **Key Churn Gap (Train_Only):** A **22.60 percentage point (pp)** advantage for Method 7 (27.46% churn) vs. Other Methods (50.06% churn).
* **Retention Advantage:** Method 7 users have **6x better retention** than users from other channels.
* **Overall Churn Range (Train_Only):** A **35-point spread** in churn rates between the best (Method 7 @ 27.46%) and worst (Method 4 @ 56.51%) channels.
* **Market Concentration:** Method 7 is the dominant channel, accounting for **47.43%** of all users.
* **Association Strength (Val_Only):** **V=0.303 (strong)**, making it 2-3x stronger than any other demographic feature (Age, City, Gender).
* **Data Missingness:** **12%** of long-tenure users are missing registration data.

---

# Extracted Insights: Statistical Documentation

## 1. Key Feature Insights & Narratives

* **`expiration_group` (Binned):** This feature acts as a marker for **failed promotional campaigns**. A high value (90+ days) does *not* mean a user is safely locked in; it means they are on a long-term promotional plan and are **96-100% likely to churn**.
* **`recency_group` (Binned):** This feature identifies the "disengagement danger zone." The highest churn risk **(72%)** is not from long-dormant users, but from "cooling" users who were last active **31-60 days ago**. These users are in an active "decision window" on whether to leave.
* **`tenure_group` (Binned):** This feature's story is non-monotonic and reveals the user lifecycle:
    * **New User Spike (0-1mo):** Highest churn risk **(55%)**.
    * **Stabilization (6-12mo):** Risk drops.
    * **Fatigue Uptick (2-3yr):** Churn risk rises again as established users become fatigued.
    * **Long-Term Loyalty (5-10yr):** Lowest churn risk **(39%)**.
* **`expiry_transact_interval` (Continuous):** This feature is redundant and adds no new information. It is simply a mathematical combination of `days_to_expiration` and `recency`.

## 2. Core Business Conclusions

* The initial analysis, which relied on linear correlation, was **COMPLETELY WRONG**. It severely underestimated all temporal features, labeling them as "weak" when they are, in fact, strong predictors.
* Binned temporal features (like `expiration_group`) are **highly competitive with, and even stronger than,** the top behavioral features.
* **Stop selling long-term (90d+) plans.** The data shows this was a **failed promotional strategy** that attracted "deal-seekers," not loyal users, resulting in a catastrophic 96-100% churn rate for that cohort.
* The critical intervention window for saving a user is at **30-45 days of inactivity**, *before* they enter the 31-60 day "danger zone" where churn spikes to 72%.
* **Tenure is confounded by survivorship and cohort effects.** On its own (in a clean cohort), it has near-zero predictive power. Its value is in capturing the non-linear lifecycle (new user risk, fatigue risk).
* **The first month (0-1mo) is the most critical retention period** for new user onboarding.
* Users face a "fatigue" risk at the **2-3 year mark**, where churn ticks up again, requiring re-engagement campaigns for established users.

## 3. Top-Line Metrics & KPIs

* **`Days to Expiration` Churn Range:** **55.45 percentage points (pp)**
* **Catastrophic Churn Segment (90d+ Expiration):** **95.60% (Train) to 100% (Val) churn**
* **`Recency` Churn Range:** **33.70 percentage points (pp)**
* **Recency "Danger Zone" (31-60d):** **71.79% churn**
* **Active User Recency (0-30d):** 38.09% churn
* **`Tenure` Churn Range:** **15.71 percentage points (pp)**
* **New User Churn (0-1mo):** **54.87% churn**
* **Lowest Churn (5-10yr Tenure):** 39.16% churn