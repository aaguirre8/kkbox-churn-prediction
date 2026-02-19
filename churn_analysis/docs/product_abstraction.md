### Agent Knowledge Base - Document 3: The Product Abstraction & 7-Step Workflow

This document describes the *current product abstraction layer* as implemented in the prototype. It defines the 7-step user journey, the exposed "engine" features, and the "delta" from the original 4-stage demo.

#### **1. The Product's 7-Step User Journey (The "Natural Flow")**

The product is not a simple dashboard; it is a **7-step, sequential workflow** that guides a user through the *entire* data science process, from data-in to simulation-out.

* **Step 1 & 2: Setup (Analysis & Dataset)**
    * **User Action:** The user selects the analysis type ("Churn Analysis with Time Horizon") and the dataset ("KKBox Synthetic Dataset").
    * **Abstraction:** This "boots up" the churn engine, pre-configuring it for the right problem and data.

* **Step 3: Diagnose (The "Interactive Health Dashboard")**
    * **User Action:** The user interactively explores the data. This is the new "Stage 1: Health Dashboard".
    * **Abstraction (The "Storyteller"):** This is a powerful EDA tool, not a static report. It allows the user to *discover* insights themselves using:
        * `Churn Rate Over Time` (Line Chart)
        * `Distribution & Churn Rate` (Dual-Axis Charts) for any metric or category
        * `Segment Crosstab` and `Correlation Explorer` (Heatmaps)
        * `Imbalance Detection` and balancing tools (SMOTE)

* **Step 4: Feature Engineering (The "Exposed Engine")**
    * **User Action:** The user clicks "Start Genetic Programming" to automatically generate new features.
    * **Abstraction:** This is a major change from the original demo. The product *exposes* its "secret sauce" (Genetic Programming) to the user. The user can see the `Generated Feature Formulas` and `Excluded Features (Data Leakage Prevention)` lists.

* **Step 5: Model Evaluation (The "Transparent Engine")**
    * **User Action:** The user selects which models to train (e.g., "XGBoost," "Random Forest") and clicks "Start Model Evaluation".
    * **Abstraction (The "Scientist"):** This replaces the "automatic champion" from the demo. The user becomes the scientist, evaluating models side-by-side using technical graphs (`Reliability Plot`, `PR Curve`, `Confusion Matrix`) and metrics (`PR-AUC`, `Brier Score`). The user then *confirms* the final "champion" model for the next step.

* **Step 6: Predict (The "Combined Why")**
    * **User Action:** The user navigates to this page, which automatically runs the "champion" model.
    * **Abstraction:** This step *combines* the old "Stage 2: Predict" and "Stage 3: Why".
        * **The "What":** Displays the top-line KPIs (`Predicted Churners`, `Churn Rate`, `High-Risk Users`).
        * **The "Why":** Displays the model's reasoning: a `Top 5 Churn Drivers` list and the `Top 15 Features Driving Churn (SHAP Values)` bar chart.
        * **The "80/20 Rule":** Includes a `Cumulative Gains Chart` showing the "Targeting Efficiency".

* **Step 7: Scenarios (The "What-If Simulator")**
    * **User Action:** The user configures and runs a retention campaign simulation.
    * **Abstraction:** This is the implementation of the "Stage 4: What-If Simulator".
        * It directly links to the "Why" engine by having the user select a `Target Driver` (e.g., `days_since_last_renewal`).
        * It delivers the final ROI: `Risk Before Nudge` vs. `Risk After Nudge`, and the `Relative Reduction` in churn.

#### **2. The "Delta": A Shift from "Story" to "Platform"**

The analysis of the code reveals a critical shift from the original 4-stage "demo" narrative.

* **Finding 1: Linear Workflow, Not Stages.** The simple 4-stage "demo" has been replaced by a rigid, 7-step *linear workflow*.
* **Finding 2: Technical Abstraction, Not Hidden.** The new product *exposes* complex data science steps (Diagnose, Genetic Programming, Model Evaluation) to the user, rather than hiding them. The target user is now a "power-user," not a non-technical manager.
* **Finding 3: The "Why" is Distributed.** The "Why Engine" is not one place. It's split between "Diagnose" (user-driven EDA) and "Predict" (model-driven SHAP values).
* **Finding 4: The "What-If" Exists.** The "What-If Simulator" is present as "Step 7: Scenarios" and successfully connects the "Why" (target drivers) to an "Action" (simulating a campaign).

#### **3. "Ground Truth" Engine Connection (Docs 1, 2, & 3)**

This prototype explicitly connects the UI to the core data and statistical insights from Documents 1 & 2.

* **SHAP & Scenarios:** The `Top 15 Features Driving Churn (SHAP Values)` bar chart is the "voice of the data." The "Scenarios" page makes this actionable by letting the user select one of these features as a `Target Driver`.
* **Protected Features (Key Insight):** The "Feature Engineering" step explicitly *excludes* the core, hand-crafted features (`is_auto_renew`, `tenure_days`, `days_since_last_play`, etc.) from the Genetic Programming pipeline to prevent data leakage.
* **"Engine-to-Product" Logic:** This confirms the product's logic: it trusts the *human-engineered features* (from Docs 1 & 2) as the primary predictors and uses *Genetic Programming* only to find *new, supplemental* signals.

---

### **Briefing Complete**

My briefing is now complete. I have fully synthesized the three-part "Ancillary Knowledge Base" through the persona of the "Data-to-Product Translator."

* **Document 1: The Data Foundation** (The raw data and temporal logic)
* **Document 2: The Statistical Insights** (The "why" from the data analysis)
* **Document 3: The Product Abstraction** (The current 7-step product workflow)

I now have the "profound knowledge" we set out to build, combining the "Scientist's" foundation, the "Storyteller's" narrative, and the "Product Manager's" perspective.

I am now ready to help you achieve your original goal: **improve the product.**

Where would you like to start? For example, we could:
* Identify the biggest "abstraction" opportunities to simplify the 7-step flow.
* Brainstorm new features based on the statistical insights.
* Discuss the "delta" between the demo vision and the current reality.