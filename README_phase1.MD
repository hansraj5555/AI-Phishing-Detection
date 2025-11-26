python -m venv venv
venv\Scripts\activate
# 🚀 Phase 1: Data Collection & Feature Engineering

Complete guide for setting up and running Phase 1 of the AI-Powered Phishing Detection System.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Installation](#installation)
3. [Project Structure](#project-structure)
4. [Quick Start](#quick-start)
5. [Detailed Usage](#detailed-usage)
6. [Features Explained](#features-explained)
7. [Troubleshooting](#troubleshooting)

---

## 🔧 Prerequisites

- **Python 3.8+**
- **pip** package manager
- **Internet connection** (for data collection)
- **4GB+ RAM** recommended

---

## 📦 Installation

### Step 1: Clone/Create Project Directory

```bash
mkdir phishing-detection
cd phishing-detection
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Create Directory Structure

```bash
mkdir -p data/raw data/processed models reports/figures
```

---

## 📁 Project Structure

```
phishing-detection/
├── data/
│   ├── raw/                    # Raw collected datasets
│   └── processed/              # Processed feature datasets
├── models/                     # Saved models and scalers
├── reports/
│   └── figures/               # EDA visualizations
├── data_collector.py          # Data collection module
├── feature_extractor.py       # Feature extraction module
├── feature_pipeline.py        # Batch processing pipeline
├── eda_analysis.py            # Exploratory data analysis
├── run_phase1.py             # Main pipeline runner
└── requirements.txt           # Dependencies
```

---

## 🚀 Quick Start

### Option 1: Full Pipeline (Recommended for First Run)

```bash
# Test with small sample first
python run_phase1.py --sample 100

# Run full pipeline
python run_phase1.py
```

### Option 2: Step-by-Step Execution

```bash
# Step 1: Collect data only
python data_collector.py

# Step 2: Extract features from collected data
python feature_pipeline.py --input data/raw/combined_dataset_YYYYMMDD.csv

# Step 3: Run EDA
python eda_analysis.py --features data/processed/features.csv
```

### Option 3: Use Existing Dataset

```bash
# If you already have a raw dataset
python run_phase1.py --skip-collection --existing-data path/to/your/dataset.csv
```

---

## 📊 Detailed Usage

### 1. Data Collection

**Automatic Collection:**
```bash
python data_collector.py
```

**Data Sources:**
- **PhishTank**: ~50,000+ verified phishing URLs
- **OpenPhish**: Real-time phishing feed (~1,000+ URLs)
- **Legitimate**: Curated list of top websites

**Output**: `data/raw/combined_dataset_YYYYMMDD.csv`

**Optional - Get PhishTank API Key:**
1. Visit: https://www.phishtank.com/api_register.php
2. Register for free API key
3. Add to code or environment variable

---

### 2. Feature Extraction

**Extract features from URLs:**

```bash
# Process full dataset
python feature_pipeline.py --input data/raw/your_dataset.csv --output data/processed/features.csv

# Process sample for testing
python feature_pipeline.py --input data/raw/your_dataset.csv --sample 500

# Use multiple cores
python feature_pipeline.py --input data/raw/your_dataset.csv --jobs 8
```

**35+ Features Extracted:**

#### URL-Based (20 features)
- `url_length`: Total character count
- `has_https`: HTTPS protocol presence
- `has_ip`: IP address instead of domain
- `has_at_symbol`: @ symbol presence
- `num_dots`: Dot count
- `num_subdomains`: Subdomain count
- `is_shortened`: URL shortener detection
- `has_suspicious_keyword`: Phishing keywords
- `has_double_slash`: Path double slashes
- `has_prefix_suffix`: Hyphen in domain
- `num_hyphens`, `num_underscores`, `num_question_marks`, `num_ampersands`, `num_equals`
- `domain_length`, `path_length`, `num_params`, `fragment_length`
- `is_trusted_tld`: TLD trust level

#### Domain-Based (5 features)
- `domain_age_days`: Domain registration age
- `domain_age_months`: Age in months
- `domain_registration_length`: Registration period
- `has_dns_record`: DNS validation
- `ssl_age_days`: SSL certificate age

#### Lexical (10 features)
- `url_entropy`: Shannon entropy
- `num_digits`, `num_letters`
- `digit_letter_ratio`: Digit/letter balance
- `upper_lower_ratio`: Case ratio
- `num_special_chars`: Special character count
- `vowel_consonant_ratio`: Linguistic pattern
- `avg_word_length`: Average word length
- `longest_word_length`: Maximum word length

---

### 3. Exploratory Data Analysis

**Generate visualizations:**

```bash
python eda_analysis.py --features data/processed/features.csv
```

**Output Visualizations:**
- `class_distribution.png`: Phishing vs. Legitimate balance
- `feature_distributions.png`: Top 15 feature distributions
- `correlation_matrix.png`: Feature correlation heatmap
- `feature_importance.png`: Top 20 discriminative features

**Output Reports:**
- `data_summary.txt`: Complete statistical summary

---

## 🎯 Features Explained

### Why These Features Matter

#### **High-Risk Indicators:**
1. **IP Address in URL**: Legitimate sites use domains
2. **Suspicious Keywords**: "login", "verify", "secure"
3. **Short Domain Age**: New domains are suspicious
4. **No HTTPS**: Legitimate sites use encryption
5. **URL Shorteners**: Hide true destination

#### **Lexical Patterns:**
- **High Entropy**: Random character strings
- **Many Special Chars**: Obfuscation attempts
- **Long URLs**: Often hide malicious parameters

#### **Domain Analysis:**
- **Young Domains**: < 6 months old = high risk
- **No DNS Records**: Invalid/suspicious domains
- **No SSL Certificate**: Untrustworthy sites

---

## 🔍 Example Feature Extraction

```python
from feature_extractor import URLFeatureExtractor

extractor = URLFeatureExtractor()

# Phishing URL example
url = "http://paypal-secure-login.com/verify?id=12345"
features = extractor.extract_all_features(url)

print(f"URL: {url}")
print(f"Length: {features['url_length']}")
print(f"HTTPS: {features['has_https']}")
print(f"Suspicious: {features['has_suspicious_keyword']}")
print(f"Domain Age: {features['domain_age_days']} days")
```

---

## 📈 Expected Output

### Sample Pipeline Output:

```
==================================================================
STEP 1: DATA COLLECTION
==================================================================
✓ Collected 45,230 URLs from PhishTank
✓ Collected 987 URLs from OpenPhish
✓ Collected 100 legitimate URLs
✓ Combined dataset: 46,317 URLs

==================================================================
STEP 2: FEATURE EXTRACTION
==================================================================
Extracting features: 100%|██████████| 46317/46317 [15:23<00:00, 50.11it/s]
✓ Saved features to data/processed/features_20250101.csv

==================================================================
STEP 3: EXPLORATORY DATA ANALYSIS
==================================================================
✓ Generated class_distribution.png
✓ Generated feature_distributions.png
✓ Generated correlation_matrix.png
✓ Generated feature_importance.png

PHASE 1 COMPLETED SUCCESSFULLY! 🎉
Duration: 1247.32 seconds
```

---

## ⚠️ Troubleshooting

### Common Issues

#### 1. **WHOIS Timeout Errors**
```
Solution: Reduce timeout or skip problematic domains
- Set timeout in feature_extractor.py
- Use try-except blocks (already implemented)
```

#### 2. **Rate Limiting**
```
Solution: Add delays between requests
- PhishTank: Max 1 request/hour (free tier)
- OpenPhish: No rate limit
- WHOIS: Add 1-2 second delays
```

#### 3. **SSL/Certificate Errors**
```
Solution: Handle exceptions gracefully
- Already implemented in feature_extractor.py
- Returns -1 for failed extractions
```

#### 4. **Memory Issues**
```
Solution: Process in batches
- Use --sample flag for testing
- Reduce batch size in feature_pipeline.py
```

#### 5. **Missing Dependencies**
```bash
# If certain features fail, install missing packages:
pip install python-whois dnspython tldextract
```

---

## 🎓 Understanding Output Metrics

### Data Quality Checks:

1. **Class Balance**
   - Ideal: 50/50 or 60/40 (phishing/legitimate)
   - Imbalanced? Use SMOTE in Phase 2

2. **Feature Completeness**
   - Check missing values (-1 indicators)
   - If >20% missing, that feature may not be useful

3. **Feature Correlation**
   - High correlation (>0.9)? Consider removing redundant features
   - Helps reduce model complexity

---

## 📚 Next Steps

After completing Phase 1:

1. ✅ **Review EDA outputs** in `reports/figures/`
2. ✅ **Check feature statistics** for anomalies
3. ✅ **Proceed to Phase 2**: Model Training
   - Train XGBoost/Random Forest
   - Hyperparameter tuning
   - Model evaluation

---

## 🤝 Tips for Success

1. **Start Small**: Always test with `--sample 100` first
2. **Monitor Progress**: Check logs for errors
3. **Validate Data**: Review collected URLs manually
4. **Save Everything**: Keep all intermediate outputs
5. **Document Changes**: Note any modifications you make

---

## 📞 Support

**Issues?**
- Check logs in console output
- Review `data_summary.txt` for insights
- Verify all dependencies installed

**Performance Optimization:**
- Use `--jobs` flag for parallel processing
- Process data in batches for large datasets
- Consider cloud computing for >100K URLs

---

## ✅ Checklist

Before moving to Phase 2, ensure:

- [ ] Dataset collected (>1,000 URLs minimum)
- [ ] Features extracted successfully
- [ ] EDA visualizations generated
- [ ] Feature distributions look reasonable
- [ ] No critical errors in logs
- [ ] Data saved in correct directories

---

## 🎉 Congratulations!

You've completed Phase 1! Your dataset is now ready for machine learning.

**What You've Accomplished:**
- ✅ Collected real phishing data
- ✅ Extracted 35+ ML features
- ✅ Performed comprehensive EDA
- ✅ Built reproducible data pipeline

**Ready for Phase 2?** Let's build the ML models! 🚀