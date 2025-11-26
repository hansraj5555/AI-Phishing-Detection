# 🚀 Phase 2: Model Training & Evaluation

Complete guide for training and evaluating phishing detection models.

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [What Phase 2 Does](#what-phase-2-does)
3. [Model Details](#model-details)
4. [Evaluation Metrics](#evaluation-metrics)
5. [Output Files](#output-files)
6. [Hyperparameter Tuning](#hyperparameter-tuning)
7. [Understanding Results](#understanding-results)
8. [Troubleshooting](#troubleshooting)

---

## 🚀 Quick Start

### Basic Training (Recommended First)
```bash
python run_phase2.py
```
**Duration**: ~30-60 seconds

### With Hyperparameter Tuning (Better Performance)
```bash
python run_phase2.py --tune
```
**Duration**: ~5-10 minutes

### Use Specific Features File
```bash
python run_phase2.py --features data/processed/features_20251102_000305.csv
```

---

## 🎯 What Phase 2 Does

### Step 1: Data Preparation
- ✅ Loads feature dataset from Phase 1
- ✅ Splits data (80% train, 20% test)
- ✅ Maintains class distribution (stratified split)

### Step 2: Model Training
- ✅ Trains **Random Forest** classifier
- ✅ Trains **XGBoost** classifier
- ✅ Handles class imbalance automatically

### Step 3: Model Evaluation
- ✅ Tests on held-out test set
- ✅ 5-fold cross-validation
- ✅ Comprehensive metrics calculation

### Step 4: Visualization
- ✅ Confusion matrices
- ✅ ROC curves
- ✅ Feature importance plots
- ✅ Model comparison charts

### Step 5: Model Persistence
- ✅ Saves trained models
- ✅ Saves best model separately
- ✅ Saves feature names for API
- ✅ Generates detailed report

---

## 🤖 Model Details

### Random Forest Classifier

**Configuration:**
```python
RandomForestClassifier(
    n_estimators=100,      # 100 decision trees
    max_depth=20,          # Maximum tree depth
    random_state=42,       # Reproducibility
    n_jobs=-1,             # Use all CPU cores
    class_weight='balanced' # Handle imbalanced data
)
```

**Strengths:**
- ✅ Robust to overfitting
- ✅ Handles non-linear relationships
- ✅ Provides feature importance
- ✅ Fast training and prediction
- ✅ Good interpretability

**Best For:**
- Baseline models
- Feature importance analysis
- Production deployment (stable)

---

### XGBoost Classifier

**Configuration:**
```python
XGBClassifier(
    n_estimators=100,      # 100 boosting rounds
    max_depth=6,           # Tree depth
    learning_rate=0.1,     # Step size
    scale_pos_weight=auto, # Handle imbalance
    eval_metric='logloss'  # Optimization metric
)
```

**Strengths:**
- ✅ State-of-the-art performance
- ✅ Gradient boosting optimization
- ✅ Handles imbalanced data well
- ✅ Built-in regularization
- ✅ Feature importance

**Best For:**
- Maximum accuracy
- Competition/benchmark models
- Final production model

---

## 📊 Evaluation Metrics

### Primary Metrics

| Metric | Description | Target |
|--------|-------------|--------|
| **Accuracy** | Overall correctness | > 95% |
| **Precision** | True positives / All positives | > 90% |
| **Recall** | True positives / Actual positives | > 95% |
| **F1-Score** | Harmonic mean of P & R | > 93% |
| **ROC-AUC** | Area under ROC curve | > 0.95 |

### Confusion Matrix Interpretation

```
                Predicted
              Legit  Phishing
Actual Legit   TN      FP      <- False Positive (bad UX)
      Phish    FN      TP      <- False Negative (dangerous!)
```

**What matters:**
- **Low FP**: Don't annoy users with false alarms
- **Low FN**: Don't miss real phishing (critical!)

### Cross-Validation
- 5-fold stratified CV
- Ensures model generalizes well
- Provides confidence intervals

---

## 📁 Output Files

### Models Directory (`models/`)

```
models/
├── random_forest_YYYYMMDD_HHMMSS.pkl  # Trained RF model
├── xgboost_YYYYMMDD_HHMMSS.pkl        # Trained XGB model
├── best_model.pkl                      # Best performing model
├── feature_names.json                  # Feature list for API
└── feature_scaler.pkl                  # From Phase 1
```

### Reports Directory (`reports/`)

```
reports/
├── training_report.txt                 # Comprehensive metrics
└── figures/
    ├── confusion_matrices.png          # Both models
    ├── roc_curves.png                  # ROC comparison
    ├── feature_importance_models.png   # Top 20 features
    └── model_comparison.png            # Side-by-side metrics
```

---

## 🎛️ Hyperparameter Tuning

### What is Hyperparameter Tuning?

Finding optimal model parameters through systematic search.

### Methods Available

#### 1. Grid Search (Exhaustive)
```bash
python hyperparameter_tuning.py --features data/processed/features.csv --method grid
```
- Tests ALL parameter combinations
- Slower but thorough
- Best for small parameter spaces

#### 2. Random Search (Faster)
```bash
python hyperparameter_tuning.py --features data/processed/features.csv --method random
```
- Tests random combinations
- Faster, still effective
- Best for large parameter spaces

### Parameters Tuned

**Random Forest:**
- `n_estimators`: [50, 100, 200]
- `max_depth`: [10, 20, 30, None]
- `min_samples_split`: [2, 5, 10]
- `min_samples_leaf`: [1, 2, 4]
- `max_features`: ['sqrt', 'log2']

**XGBoost:**
- `n_estimators`: [50, 100, 200]
- `max_depth`: [3, 6, 9]
- `learning_rate`: [0.01, 0.1, 0.3]
- `subsample`: [0.8, 1.0]
- `colsample_bytree`: [0.8, 1.0]

### When to Tune?

| Scenario | Recommendation |
|----------|---------------|
| **Development** | Skip tuning (use defaults) |
| **Portfolio Demo** | Basic tuning (quick) |
| **Production** | Full tuning (best results) |
| **Research** | Extensive tuning + ensemble |

---

## 📈 Understanding Results

### Sample Training Report

```
======================================================================
PHISHING DETECTION - MODEL TRAINING REPORT
======================================================================

Dataset Information:
  Total samples: 100
  Training samples: 80
  Test samples: 20
  Number of features: 34
  Phishing samples: 77 (77.0%)
  Legitimate samples: 23 (23.0%)

======================================================================
MODEL PERFORMANCE COMPARISON
======================================================================

Random Forest:
  Accuracy:  0.9500
  Precision: 0.9333
  Recall:    0.9333
  F1-Score:  0.9333
  ROC-AUC:   0.9787
  CV F1:     0.9200 (+/- 0.0400)

XGBoost:
  Accuracy:  0.9750
  Precision: 0.9667
  Recall:    0.9667
  F1-Score:  0.9667
  ROC-AUC:   0.9894
  CV F1:     0.9450 (+/- 0.0350)

======================================================================
BEST MODEL: XGBoost
F1-Score: 0.9667
======================================================================
```

### What These Numbers Mean

#### Excellent (95%+)
- ✅ Production-ready
- ✅ Deploy with confidence
- ✅ Portfolio-worthy

#### Good (85-95%)
- ⚠️ Needs improvement
- ⚠️ Consider feature engineering
- ⚠️ Try hyperparameter tuning

#### Poor (<85%)
- ❌ Check data quality
- ❌ More features needed
- ❌ Class imbalance issues

---

## 🔍 Feature Importance Analysis

### Top Features (Typical)

1. **url_length** - Long URLs often phishing
2. **url_entropy** - Random character patterns
3. **has_suspicious_keyword** - "login", "verify", etc.
4. **num_dots** - Excessive subdomains
5. **has_https** - Missing encryption
6. **num_special_chars** - Obfuscation attempts
7. **domain_length** - Suspiciously long domains
8. **has_prefix_suffix** - Hyphens in domain
9. **num_subdomains** - Too many subdomains
10. **digit_letter_ratio** - Unusual character mix

### Using Feature Importance

**For Model Improvement:**
- Focus on top 10-15 features
- Remove low-importance features
- Engineer new related features

**For Explainability:**
- Show users why URL is flagged
- Build trust in predictions
- Educate about phishing patterns

---

## 🐛 Troubleshooting

### Issue: Low Accuracy (<85%)

**Possible Causes:**
1. Insufficient data
2. Poor feature quality
3. Extreme class imbalance

**Solutions:**
```bash
# Collect more data
python data_collector.py

# Re-run with network features
python run_phase1.py --enable-network

# Try hyperparameter tuning
python run_phase2.py --tune
```

### Issue: High False Positive Rate

**Problem:** Legitimate sites flagged as phishing

**Solutions:**
- Adjust classification threshold
- Collect more legitimate examples
- Review suspicious_keywords list
- Use precision-optimized models

### Issue: High False Negative Rate

**Problem:** Missing real phishing sites (dangerous!)

**Solutions:**
- Prioritize recall over precision
- Ensemble multiple models
- Add more phishing-specific features
- Use stricter thresholds

### Issue: Overfitting (High Train, Low Test Scores)

**Solutions:**
- Increase `max_depth` limits
- Add regularization
- Collect more training data
- Use cross-validation

### Issue: Models Too Large

**Solutions:**
- Reduce `n_estimators`
- Limit `max_depth`
- Remove low-importance features
- Use model compression

---

## 📊 Model Comparison Guide

### When to Use Random Forest

✅ **Use RF when:**
- Need fast training/inference
- Want interpretable results
- Require stable predictions
- Have limited computational resources
- Building baseline/prototype

### When to Use XGBoost

✅ **Use XGB when:**
- Need maximum accuracy
- Have computational resources
- Can accept longer training
- Want cutting-edge performance
- Building production system

### Ensemble Both (Advanced)

```python
# Voting classifier
from sklearn.ensemble import VotingClassifier

ensemble = VotingClassifier(
    estimators=[
        ('rf', random_forest),
        ('xgb', xgboost)
    ],
    voting='soft'  # Use probabilities
)
```

---

## 🎯 Performance Benchmarks

### Expected Results by Dataset Size

| Dataset Size | Expected Accuracy | Training Time |
|--------------|-------------------|---------------|
| 100 samples | 85-90% | 5 seconds |
| 1,000 samples | 90-95% | 20 seconds |
| 10,000 samples | 95-98% | 2 minutes |
| 100,000 samples | 97-99% | 15 minutes |

### Industry Benchmarks

| Source | Accuracy | Notes |
|--------|----------|-------|
| Academic Papers | 95-98% | Research datasets |
| Commercial Tools | 97-99% | Large proprietary data |
| This Project | 95-99% | Depends on dataset |

---

## ✅ Checklist Before Phase 3

Before proceeding to API development:

- [ ] Training completed successfully
- [ ] Both models trained (RF + XGB)
- [ ] Test accuracy > 90%
- [ ] Confusion matrices reviewed
- [ ] ROC-AUC > 0.90
- [ ] Best model saved
- [ ] Training report generated
- [ ] Feature importance analyzed
- [ ] Visualizations look correct
- [ ] No critical errors in logs

---

## 🎓 Key Takeaways

1. **XGBoost typically outperforms Random Forest** on this task
2. **Class imbalance is handled** via `class_weight` and `scale_pos_weight`
3. **Cross-validation ensures generalization** to unseen data
4. **Feature importance guides** future improvements
5. **Both precision and recall matter** for phishing detection

---

## 🚀 Next Steps

After Phase 2 completes:

1. ✅ **Review** `reports/training_report.txt`
2. ✅ **Check** visualizations in `reports/figures/`
3. ✅ **Verify** models saved in `models/`
4. ✅ **Proceed to Phase 3**: FastAPI Backend Development

---

## 📞 Quick Commands Reference

```bash
# Basic training
python run_phase2.py

# With tuning
python run_phase2.py --tune

# Specific features file
python run_phase2.py --features data/processed/features.csv

# Standalone tuning
python hyperparameter_tuning.py --features data/processed/features.csv --method random

# Just train one model
python model_trainer.py --features data/processed/features.csv
```

---

## 🎉 Success Criteria

Phase 2 is successful when:
- ✅ Models trained without errors
- ✅ F1-Score > 0.90
- ✅ ROC-AUC > 0.95
- ✅ All visualizations generated
- ✅ Training report created
- ✅ Models saved to disk

**Ready for Phase 3!** 🚀