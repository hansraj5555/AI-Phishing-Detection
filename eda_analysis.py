"""
Exploratory Data Analysis for Phishing Detection
Visualize patterns and feature importance
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class PhishingEDA:
    """Exploratory Data Analysis for phishing dataset"""
    
    def __init__(self, features_csv):
        self.df = pd.read_csv(features_csv)
        self.output_dir = Path('reports/figures')
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Loaded dataset: {len(self.df)} samples")
        logger.info(f"Features: {len([col for col in self.df.columns if col not in ['label', 'url']])}")
    
    def class_distribution(self):
        """Analyze class distribution"""
        logger.info("\n" + "="*60)
        logger.info("CLASS DISTRIBUTION")
        logger.info("="*60)
        
        counts = self.df['label'].value_counts()
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
        
        # Bar plot
        ax1.bar(['Legitimate', 'Phishing'], counts.values, color=['green', 'red'])
        ax1.set_ylabel('Count')
        ax1.set_title('Class Distribution')
        ax1.grid(axis='y', alpha=0.3)
        
        # Pie chart
        ax2.pie(counts.values, labels=['Legitimate', 'Phishing'], 
                autopct='%1.1f%%', colors=['green', 'red'], startangle=90)
        ax2.set_title('Class Proportion')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'class_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Legitimate URLs: {counts[0]} ({counts[0]/len(self.df)*100:.1f}%)")
        logger.info(f"Phishing URLs: {counts[1]} ({counts[1]/len(self.df)*100:.1f}%)")
        
        return counts
    
    def feature_distributions(self, top_n=15):
        """Plot distributions of top features"""
        logger.info(f"\nVisualizing top {top_n} feature distributions...")
        
        feature_cols = [col for col in self.df.columns if col not in ['label', 'url']]
        
        # Calculate feature importance (variance between classes)
        importance = {}
        for col in feature_cols:
            phishing_mean = self.df[self.df['label'] == 1][col].mean()
            legit_mean = self.df[self.df['label'] == 0][col].mean()
            importance[col] = abs(phishing_mean - legit_mean)
        
        # Get top features
        top_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:top_n]
        top_feature_names = [f[0] for f in top_features]
        
        # Create subplots
        n_rows = (top_n + 2) // 3
        fig, axes = plt.subplots(n_rows, 3, figsize=(18, n_rows * 4))
        axes = axes.flatten()
        
        for idx, feature in enumerate(top_feature_names):
            ax = axes[idx]
            
            # Get data
            phishing_data = self.df[self.df['label'] == 1][feature]
            legit_data = self.df[self.df['label'] == 0][feature]
            
            # Plot
            ax.hist(legit_data, bins=30, alpha=0.5, label='Legitimate', color='green')
            ax.hist(phishing_data, bins=30, alpha=0.5, label='Phishing', color='red')
            ax.set_xlabel(feature)
            ax.set_ylabel('Frequency')
            ax.set_title(f'{feature}')
            ax.legend()
            ax.grid(alpha=0.3)
        
        # Remove empty subplots
        for idx in range(len(top_feature_names), len(axes)):
            fig.delaxes(axes[idx])
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'feature_distributions.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved feature distributions to {self.output_dir / 'feature_distributions.png'}")
    
    def correlation_matrix(self):
        """Generate correlation heatmap"""
        logger.info("\nGenerating correlation matrix...")
        
        feature_cols = [col for col in self.df.columns if col not in ['label', 'url']]
        
        # Calculate correlation
        corr = self.df[feature_cols].corr()
        
        # Plot
        plt.figure(figsize=(20, 16))
        sns.heatmap(corr, cmap='coolwarm', center=0, 
                   square=True, linewidths=0.5,
                   cbar_kws={"shrink": 0.8})
        plt.title('Feature Correlation Matrix', fontsize=16, pad=20)
        plt.tight_layout()
        plt.savefig(self.output_dir / 'correlation_matrix.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        # Find highly correlated features
        high_corr = []
        for i in range(len(corr.columns)):
            for j in range(i+1, len(corr.columns)):
                if abs(corr.iloc[i, j]) > 0.8:
                    high_corr.append((corr.columns[i], corr.columns[j], corr.iloc[i, j]))
        
        if high_corr:
            logger.info(f"\nHighly correlated features (|r| > 0.8):")
            for feat1, feat2, corr_val in high_corr:
                logger.info(f"  {feat1} <-> {feat2}: {corr_val:.3f}")
        
        logger.info(f"✓ Saved correlation matrix to {self.output_dir / 'correlation_matrix.png'}")
    
    def feature_importance_analysis(self):
        """Analyze feature importance using simple statistics"""
        logger.info("\nAnalyzing feature importance...")
        
        feature_cols = [col for col in self.df.columns if col not in ['label', 'url']]
        
        importance_data = []
        for col in feature_cols:
            phishing = self.df[self.df['label'] == 1][col]
            legit = self.df[self.df['label'] == 0][col]
            
            importance_data.append({
                'feature': col,
                'phishing_mean': phishing.mean(),
                'legitimate_mean': legit.mean(),
                'difference': abs(phishing.mean() - legit.mean()),
                'phishing_std': phishing.std(),
                'legitimate_std': legit.std()
            })
        
        importance_df = pd.DataFrame(importance_data)
        importance_df = importance_df.sort_values('difference', ascending=False)
        
        # Plot top 20
        top_20 = importance_df.head(20)
        
        fig, ax = plt.subplots(figsize=(12, 10))
        y_pos = np.arange(len(top_20))
        
        ax.barh(y_pos, top_20['difference'], color='steelblue')
        ax.set_yticks(y_pos)
        ax.set_yticklabels(top_20['feature'])
        ax.invert_yaxis()
        ax.set_xlabel('Mean Absolute Difference')
        ax.set_title('Top 20 Most Discriminative Features', fontsize=14, pad=20)
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'feature_importance.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved feature importance to {self.output_dir / 'feature_importance.png'}")
        
        return importance_df
    
    def generate_summary_report(self):
        """Generate comprehensive summary report"""
        logger.info("\nGenerating summary report...")
        
        report = []
        report.append("="*60)
        report.append("PHISHING DETECTION - DATA SUMMARY REPORT")
        report.append("="*60)
        report.append(f"\nDataset Size: {len(self.df):,} samples")
        report.append(f"Number of Features: {len([col for col in self.df.columns if col not in ['label', 'url']])}")
        
        # Class distribution
        counts = self.df['label'].value_counts()
        report.append(f"\nClass Distribution:")
        report.append(f"  Legitimate: {counts[0]:,} ({counts[0]/len(self.df)*100:.1f}%)")
        report.append(f"  Phishing: {counts[1]:,} ({counts[1]/len(self.df)*100:.1f}%)")
        
        # Feature statistics
        feature_cols = [col for col in self.df.columns if col not in ['label', 'url']]
        report.append(f"\nFeature Statistics:")
        report.append(f"  Total features: {len(feature_cols)}")
        report.append(f"  Missing values: {self.df[feature_cols].isnull().sum().sum()}")
        
        # Save report
        report_text = '\n'.join(report)
        with open(self.output_dir.parent / 'data_summary.txt', 'w') as f:
            f.write(report_text)
        
        print("\n" + report_text)
        logger.info(f"\n✓ Saved summary report to {self.output_dir.parent / 'data_summary.txt'}")
    
    def run_full_analysis(self):
        """Run complete EDA pipeline"""
        logger.info("\nStarting full EDA pipeline...")
        
        # 1. Class distribution
        self.class_distribution()
        
        # 2. Feature distributions
        self.feature_distributions()
        
        # 3. Correlation analysis
        self.correlation_matrix()
        
        # 4. Feature importance
        self.feature_importance_analysis()
        
        # 5. Summary report
        self.generate_summary_report()
        
        logger.info("\n" + "="*60)
        logger.info("EDA COMPLETE!")
        logger.info(f"All visualizations saved to: {self.output_dir}")
        logger.info("="*60)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='EDA for Phishing Detection')
    parser.add_argument('--features', type=str, required=True,
                       help='Path to features CSV file')
    
    args = parser.parse_args()
    
    # Run EDA
    eda = PhishingEDA(args.features)
    eda.run_full_analysis()


if __name__ == "__main__":
    main()