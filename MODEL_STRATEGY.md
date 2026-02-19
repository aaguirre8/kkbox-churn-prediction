## Statistical Implications for Modeling

### Problem 1: Validation Performance Will Be Inflated

**Why:** 93% of validation users have historical data from training.

**Consequence:** Your validation AUC will be higher than real-world performance on new users.

**Example:**
- Validation AUC = 0.85
- But 93% of this is on users with history (easier task)
- Performance on new users might only be 0.70

**This is NOT cheating** — it's a consequence of the temporal structure. But you must understand and report it.

### Problem 2: Three Distinct Prediction Tasks

Your validation set contains three populations with fundamentally different characteristics:

| Population | N | Churn Rate | Model Has History? |
|-----------|---|------------|-------------------|
| Overlapping users | 868,533 | 5.28% | ✓ Yes (from train) |
| Unique to validation | 60,891 | 23.22% | ✗ No |
| Unique to train | 122,303 | 42.42% | N/A (not in validation) |

A single overall AUC hides whether your model works for all three groups or just one.

### Problem 3: Class Imbalance Varies by Group

- **Overlapping users:** 5.28% churn → Highly imbalanced, but learnable
- **Unique users:** 23.22% churn → Less imbalanced, harder to predict
- **Unique to train:** 42.42% churn → Extremely high risk, but model never evaluated on them

Standard techniques like SMOTE or class weights optimize for overall churn rate (6.45%).

**But optimal threshold for overlapping users ≠ optimal threshold for unique users.**


## Recommended Actions

### Action 1: Report Stratified Performance (MANDATORY)

After training any model, compute AUC separately for:

- **Overlapping users** (868k, 5.28% churn)
- **Unique users** (61k, 23.22% churn)
- **Overall** (929k, 6.45% churn)

**Template code:**
```python
# After model.predict(X_val)overlap_users = set(df_train['msno']) & set(df_val['msno'])overlap_mask = df_val['msno'].isin(overlap_users)auc_overlap = roc_auc_score(y_val[overlap_mask], y_pred[overlap_mask])auc_unique = roc_auc_score(y_val[~overlap_mask], y_pred[~overlap_mask])auc_overall = roc_auc_score(y_val, y_pred)print(f"AUC (overlap, N={overlap_mask.sum():,}): {auc_overlap:.4f}")print(f"AUC (unique, N={(~overlap_mask).sum():,}): {auc_unique:.4f}")print(f"AUC (overall): {auc_overall:.4f}")
```
Why: This tells you whether your model generalizes to new users or only works on users with history.
Action 2: Consider Adding "Past Churn" as a Meta-Feature
For overlapping users in validation, you know whether they churned in the previous period.
Test whether this improves performance:
```python
# Add past churn as feature for validation overlapping usersdf_val['past_churn'] = df_val['msno'].map(    df_train.set_index('msno')['is_churn']).fillna(-1)  # -1 for unique users (no history)# Train model with this feature included# Compare stratified AUC with vs. without past_churn
```
Hypothesis: Past churn is a strong predictor (see 0.80% "Churn → Churn" rate).
Caveat: This feature is only available for 93% of users. For new users, you must impute or use a separate model.
Action 3: Decide on Deployment Scenario
What is your production use case?
Scenario A: Predict churn for existing subscribers
→ Overlapping user performance is your KPI
→ Overall AUC is acceptable metric
→ You WILL have historical data in production
Scenario B: Predict churn for new signups
→ Unique user performance is your KPI
→ Overall AUC is misleading
→ Consider training a separate model for cold-start users
Scenario C: Both
→ Report both metrics
→ Consider ensemble approach: Use model with history for existing users, demographic-only model for new users
Action 4: Proceed with Feature Analysis (On Train Only)
Continue with your original plan:
Analyze features using df_train only
Build feature engineering pipeline
Apply to both train and validation
Model and evaluate with stratified metrics
No changes needed to your workflow — just report metrics differently at the end.
Key Lessons for Time-Series Problems
Lesson 1: Temporal Splits ≠ Random Splits
Random split:
Shuffles all observations
Assigns 80% to train, 20% to validation
Assumes i.i.d.
Temporal split:
Splits by time boundary
Same entities can appear in both sets
Violates independence
When to use each:
Random: For tabular data with no time component
Temporal: For time-series, sequences, panel data
Lesson 2: Survivorship Bias is Real
Definition: Only observing entities that "survived" to a later time point biases your sample.
Your case:
Overlapping users survived from Jan → Feb
Unique-to-train users did NOT survive
Overlapping users are lower-risk by construction
How to detect: Compare churn rates between overlapping and unique users. If difference >5pp, survivorship bias is present.
Lesson 3: Validation Performance on Panel Data is Optimistic
Because: Model leverages within-entity correlation (past behavior predicts future behavior).
This is NOT invalid — it reflects real production conditions IF you'll have historical data.
But: You must report stratified metrics to show performance on new entities (cold start).
Lesson 4: Base Rates Matter More Than You Think
Group	N	Churn Rate
Overlapping	868,533	5.28%
Unique	60,891	23.22%
Implication: A model optimized for 6.45% overall churn will be:
Overly conservative for overlapping users (predicts too much churn)
Overly aggressive for unique users (predicts too little churn)
Solution: Calibrate decision thresholds separately by group, or train separate models.