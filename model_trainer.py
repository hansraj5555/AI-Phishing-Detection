"""
Model Training Module for Phishing Detection
Trains and evaluates XGBoost and Random Forest models
"""

import pandas as pd
import numpy as np
import joblib
import json
from pathlib import Path
from datetime import datetime
import logging
# add near your other model imports
from catboost import CatBoostClassifier, Pool, cv as catboost_cv


from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report, roc_auc_score, roc_curve
)
from sklearn.preprocessing import StandardScaler
import xgboost as xgb

import matplotlib.pyplot as plt
import seaborn as sns

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PhishingModelTrainer:
    """Train and evaluate phishing detection models"""
    
    def __init__(self, features_csv, output_dir='models'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.figures_dir = Path('reports/figures')
        self.figures_dir.mkdir(parents=True, exist_ok=True)
        
        # Load data
        logger.info(f"Loading data from {features_csv}")
        self.df = pd.read_csv(features_csv)
        
        # Separate features and labels
        self.X = self.df.drop(['label', 'url'], axis=1, errors='ignore')
        self.y = self.df['label']
        
        logger.info(f"Dataset: {len(self.df)} samples")
        logger.info(f"Features: {self.X.shape[1]} features")
        logger.info(f"Class distribution: Phishing={sum(self.y==1)}, Legitimate={sum(self.y==0)}")
        
        # Train-test split
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, self.y, test_size=0.2, random_state=42, stratify=self.y
        )
        
        logger.info(f"Training set: {len(self.X_train)} samples")
        logger.info(f"Test set: {len(self.X_test)} samples")
        
        self.models = {}
        self.results = {}
    def train_catboost(self,
                   iterations=1000,
                   learning_rate=0.05,
                   depth=6,
                   l2_leaf_reg=3,
                   subsample=0.8,
                   colsample_bylevel=0.8,
                   early_stopping_rounds=50,
                   verbose=100):
        # Train CatBoost classifier with early stopping and cv-based best iteration
        logger.info("\n" + "="*60)
        logger.info("TRAINING CATBOOST")
        logger.info("="*60)

        # Compute class weights for imbalance (CatBoost accepts class_weights)
        # class_weights expects a dict {class_label: weight}
        neg = sum(self.y_train == 0)
        pos = sum(self.y_train == 1)
        if pos == 0:
            scale = 1.0
        else:
            scale = neg / pos
        class_weights = {0: 1.0, 1: float(scale)}

        # Prepare Pool objects (no categorical features by default)
        train_pool = Pool(self.X_train, self.y_train)  # add cat_features param if you have them
        eval_pool = Pool(self.X_test, self.y_test)

        cb = CatBoostClassifier(
            iterations=iterations,
            learning_rate=learning_rate,
            depth=depth,
            l2_leaf_reg=l2_leaf_reg,
            subsample=subsample,
            colsample_bylevel=colsample_bylevel,
            random_seed=42,
            verbose=verbose,
            eval_metric='AUC',
            task_type='CPU',
            border_count=128,
            early_stopping_rounds=early_stopping_rounds,
            class_weights=class_weights,
            grow_policy='Lossguide'  # often helps generalization for larger datasets
        )

        logger.info("Performing initial training with early stopping (on test/validation set)...")
        cb.fit(
            train_pool,
            eval_set=eval_pool,
            use_best_model=True,
            verbose=verbose
        )

        # Predictions
        y_pred = cb.predict(self.X_test)
        y_pred_proba = cb.predict_proba(self.X_test)[:, 1]

        # Evaluate
        results = self._evaluate_model(cb, y_pred, y_pred_proba, "CatBoost")

        # Cross-validation using CatBoost's cv (optional) to estimate stable AUC/F1
        logger.info("Running CatBoost CV to estimate performance and best iteration...")
        catboost_pool = Pool(self.X, self.y)
        cv_params = {
            'iterations': iterations,
            'learning_rate': learning_rate,
            'depth': depth,
            'l2_leaf_reg': l2_leaf_reg,
            'subsample': subsample,
            'colsample_bylevel': colsample_bylevel,
            'random_seed': 42,
            'loss_function': 'Logloss',
            'eval_metric': 'AUC',
        }

        try:
            cv_results = catboost_cv(pool=catboost_pool, params=cv_params, fold_count=5, verbose=False)
            # cv_results is a DataFrame-like dict; best iteration estimate:
            if 'test-AUC-mean' in cv_results.columns:
                best_auc = cv_results['test-AUC-mean'].max()
                best_iter = cv_results['train-Logloss-mean'].idxmin()
                results['cv_auc_mean'] = float(best_auc)
                results['cv_best_iter'] = int(best_iter)
                logger.info(f"CatBoost CV AUC (mean): {best_auc:.4f}; approx best iter index: {best_iter}")
        except Exception as e:
            logger.warning(f"CatBoost CV failed or unavailable: {e}")

        # Feature importance (CatBoost native)
        try:
            fi = cb.get_feature_importance(train_pool, type='FeatureImportance')
            feature_importance = pd.DataFrame({
                'feature': self.X.columns,
                'importance': fi
            }).sort_values('importance', ascending=False)
            results['feature_importance'] = feature_importance
        except Exception:
            logger.warning("Could not compute CatBoost feature importance via get_feature_importance.")
            results['feature_importance'] = pd.DataFrame({
                'feature': self.X.columns,
                'importance': [0]*len(self.X.columns)
            })

        self.models['catboost'] = cb
        self.results['catboost'] = results

        return cb, results

    
    def train_random_forest(self, n_estimators=100, max_depth=None):
        """Train Random Forest classifier"""
        logger.info("\n" + "="*60)
        logger.info("TRAINING RANDOM FOREST")
        logger.info("="*60)
        
        rf = RandomForestClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=42,
            n_jobs=-1,
            class_weight='balanced'  # Handle class imbalance
        )
        
        logger.info("Training model...")
        rf.fit(self.X_train, self.y_train)
        
        # Predictions
        y_pred = rf.predict(self.X_test)
        y_pred_proba = rf.predict_proba(self.X_test)[:, 1]
        
        # Evaluate
        results = self._evaluate_model(rf, y_pred, y_pred_proba, "Random Forest")
        
        # Cross-validation
        cv_scores = cross_val_score(rf, self.X_train, self.y_train, cv=5, scoring='f1')
        results['cv_f1_mean'] = cv_scores.mean()
        results['cv_f1_std'] = cv_scores.std()
        
        logger.info(f"Cross-validation F1: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.X.columns,
            'importance': rf.feature_importances_
        }).sort_values('importance', ascending=False)
        
        results['feature_importance'] = feature_importance
        
        self.models['random_forest'] = rf
        self.results['random_forest'] = results
        
        return rf, results
    
    def train_xgboost(self, n_estimators=100, max_depth=6, learning_rate=0.1):
        """Train XGBoost classifier"""
        logger.info("\n" + "="*60)
        logger.info("TRAINING XGBOOST")
        logger.info("="*60)
        
        # Calculate scale_pos_weight for imbalanced data
        scale_pos_weight = sum(self.y_train == 0) / sum(self.y_train == 1)
        
        xgb_model = xgb.XGBClassifier(
            n_estimators=n_estimators,
            max_depth=max_depth,
            learning_rate=learning_rate,
            random_state=42,
            n_jobs=-1,
            scale_pos_weight=scale_pos_weight,
            eval_metric='logloss'
        )
        
        logger.info("Training model...")
        xgb_model.fit(self.X_train, self.y_train)
        
        # Predictions
        y_pred = xgb_model.predict(self.X_test)
        y_pred_proba = xgb_model.predict_proba(self.X_test)[:, 1]
        
        # Evaluate
        results = self._evaluate_model(xgb_model, y_pred, y_pred_proba, "XGBoost")
        
        # Cross-validation
        cv_scores = cross_val_score(xgb_model, self.X_train, self.y_train, cv=5, scoring='f1')
        results['cv_f1_mean'] = cv_scores.mean()
        results['cv_f1_std'] = cv_scores.std()
        
        logger.info(f"Cross-validation F1: {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Feature importance
        feature_importance = pd.DataFrame({
            'feature': self.X.columns,
            'importance': xgb_model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        results['feature_importance'] = feature_importance
        
        self.models['xgboost'] = xgb_model
        self.results['xgboost'] = results
        
        return xgb_model, results
    
    def _evaluate_model(self, model, y_pred, y_pred_proba, model_name):
        """Evaluate model performance"""
        results = {
            'model_name': model_name,
            'accuracy': accuracy_score(self.y_test, y_pred),
            'precision': precision_score(self.y_test, y_pred),
            'recall': recall_score(self.y_test, y_pred),
            'f1_score': f1_score(self.y_test, y_pred),
            'roc_auc': roc_auc_score(self.y_test, y_pred_proba),
            'confusion_matrix': confusion_matrix(self.y_test, y_pred)
        }
        
        logger.info(f"\n{model_name} Performance:")
        logger.info(f"  Accuracy:  {results['accuracy']:.4f}")
        logger.info(f"  Precision: {results['precision']:.4f}")
        logger.info(f"  Recall:    {results['recall']:.4f}")
        logger.info(f"  F1-Score:  {results['f1_score']:.4f}")
        logger.info(f"  ROC-AUC:   {results['roc_auc']:.4f}")
        
        return results
    
    def plot_confusion_matrices(self):
        """Plot confusion matrices for all models"""
        logger.info("\nGenerating confusion matrices...")
        
        n_models = len(self.models)
        fig, axes = plt.subplots(1, n_models, figsize=(6*n_models, 5))
        
        if n_models == 1:
            axes = [axes]
        
        for idx, (model_name, results) in enumerate(self.results.items()):
            cm = results['confusion_matrix']
            
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[idx],
                       cbar_kws={'label': 'Count'})
            axes[idx].set_title(f'{results["model_name"]} Confusion Matrix')
            axes[idx].set_ylabel('True Label')
            axes[idx].set_xlabel('Predicted Label')
            axes[idx].set_xticklabels(['Legitimate', 'Phishing'])
            axes[idx].set_yticklabels(['Legitimate', 'Phishing'])
        
        plt.tight_layout()
        output_path = self.figures_dir / 'confusion_matrices.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved confusion matrices to {output_path}")
    
    def plot_roc_curves(self):
        """Plot ROC curves for all models"""
        logger.info("\nGenerating ROC curves...")
        
        plt.figure(figsize=(10, 8))
        
        for model_name, model in self.models.items():
            y_pred_proba = model.predict_proba(self.X_test)[:, 1]
            fpr, tpr, _ = roc_curve(self.y_test, y_pred_proba)
            auc = self.results[model_name]['roc_auc']
            
            plt.plot(fpr, tpr, label=f'{self.results[model_name]["model_name"]} (AUC={auc:.4f})', linewidth=2)
        
        plt.plot([0, 1], [0, 1], 'k--', label='Random Classifier', linewidth=1)
        plt.xlabel('False Positive Rate', fontsize=12)
        plt.ylabel('True Positive Rate', fontsize=12)
        plt.title('ROC Curves - Phishing Detection Models', fontsize=14, pad=20)
        plt.legend(fontsize=10)
        plt.grid(alpha=0.3)
        
        output_path = self.figures_dir / 'roc_curves.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved ROC curves to {output_path}")
    
    def plot_feature_importance(self, top_n=20):
        """Plot feature importance for all models"""
        logger.info(f"\nGenerating feature importance plots (top {top_n})...")
        
        n_models = len(self.models)
        fig, axes = plt.subplots(1, n_models, figsize=(8*n_models, 10))
        
        if n_models == 1:
            axes = [axes]
        
        for idx, (model_name, results) in enumerate(self.results.items()):
            feat_imp = results['feature_importance'].head(top_n)
            
            axes[idx].barh(range(len(feat_imp)), feat_imp['importance'], color='steelblue')
            axes[idx].set_yticks(range(len(feat_imp)))
            axes[idx].set_yticklabels(feat_imp['feature'])
            axes[idx].invert_yaxis()
            axes[idx].set_xlabel('Importance')
            axes[idx].set_title(f'{results["model_name"]}\nTop {top_n} Features')
            axes[idx].grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        output_path = self.figures_dir / 'feature_importance_models.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved feature importance to {output_path}")
    
    def plot_model_comparison(self):
        """Plot comparison of all models"""
        logger.info("\nGenerating model comparison...")
        
        metrics = ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']
        model_names = [r['model_name'] for r in self.results.values()]
        
        data = {metric: [self.results[m][metric] for m in self.results.keys()] 
                for metric in metrics}
        
        df_comparison = pd.DataFrame(data, index=model_names)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        df_comparison.plot(kind='bar', ax=ax, width=0.8)
        
        ax.set_ylabel('Score', fontsize=12)
        ax.set_title('Model Performance Comparison', fontsize=14, pad=20)
        ax.set_xticklabels(model_names, rotation=0)
        ax.legend(title='Metrics', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax.set_ylim([0, 1.1])
        ax.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for container in ax.containers:
            ax.bar_label(container, fmt='%.3f', padding=3)
        
        plt.tight_layout()
        output_path = self.figures_dir / 'model_comparison.png'
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"✓ Saved model comparison to {output_path}")
        
        return df_comparison
    
    def save_models(self):
        """Save trained models"""
        logger.info("\nSaving models...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        for model_name, model in self.models.items():
            model_path = self.output_dir / f'{model_name}_{timestamp}.pkl'
            joblib.dump(model, model_path)
            logger.info(f"✓ Saved {model_name} to {model_path}")
        
        # Save best model separately
        best_model_name = max(self.results.keys(), 
                             key=lambda k: self.results[k]['f1_score'])
        best_model_path = self.output_dir / 'best_model.pkl'
        joblib.dump(self.models[best_model_name], best_model_path)
        logger.info(f"✓ Saved best model ({best_model_name}) to {best_model_path}")
        
        # Save feature names
        feature_names_path = self.output_dir / 'feature_names.json'
        with open(feature_names_path, 'w') as f:
            json.dump(list(self.X.columns), f)
        logger.info(f"✓ Saved feature names to {feature_names_path}")
    
    def generate_report(self):
        """Generate comprehensive training report"""
        logger.info("\nGenerating training report...")
        
        report = []
        report.append("="*70)
        report.append("PHISHING DETECTION - MODEL TRAINING REPORT")
        report.append("="*70)
        report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"\nDataset Information:")
        report.append(f"  Total samples: {len(self.df)}")
        report.append(f"  Training samples: {len(self.X_train)}")
        report.append(f"  Test samples: {len(self.X_test)}")
        report.append(f"  Number of features: {self.X.shape[1]}")
        report.append(f"  Phishing samples: {sum(self.y==1)} ({sum(self.y==1)/len(self.y)*100:.1f}%)")
        report.append(f"  Legitimate samples: {sum(self.y==0)} ({sum(self.y==0)/len(self.y)*100:.1f}%)")
        
        report.append("\n" + "="*70)
        report.append("MODEL PERFORMANCE COMPARISON")
        report.append("="*70)
        
        for model_name, results in self.results.items():
            report.append(f"\n{results['model_name']}:")
            report.append(f"  Accuracy:  {results['accuracy']:.4f}")
            report.append(f"  Precision: {results['precision']:.4f}")
            report.append(f"  Recall:    {results['recall']:.4f}")
            report.append(f"  F1-Score:  {results['f1_score']:.4f}")
            report.append(f"  ROC-AUC:   {results['roc_auc']:.4f}")
            report.append(f"  CV F1:     {results['cv_f1_mean']:.4f} (+/- {results['cv_f1_std']:.4f})")
            
            cm = results['confusion_matrix']
            report.append(f"\n  Confusion Matrix:")
            report.append(f"    TN={cm[0,0]:>4}  FP={cm[0,1]:>4}")
            report.append(f"    FN={cm[1,0]:>4}  TP={cm[1,1]:>4}")
        
        # Best model
        best_model_name = max(self.results.keys(), 
                             key=lambda k: self.results[k]['f1_score'])
        report.append("\n" + "="*70)
        report.append(f"BEST MODEL: {self.results[best_model_name]['model_name']}")
        report.append(f"F1-Score: {self.results[best_model_name]['f1_score']:.4f}")
        report.append("="*70)
        
        report_text = '\n'.join(report)
        
        # Save report
        report_path = Path('reports') / 'training_report.txt'
        with open(report_path, 'w') as f:
            f.write(report_text)
        
        print("\n" + report_text)
        logger.info(f"\n✓ Saved training report to {report_path}")
    
    def run_full_training(self):
        """Run complete training pipeline"""
        logger.info("\n" + "="*70)
        logger.info("STARTING MODEL TRAINING PIPELINE")
        logger.info("="*70)
        
        # Train models
        self.train_catboost(iterations=1000, learning_rate=0.05, depth=6, early_stopping_rounds=50)
        self.train_random_forest(n_estimators=100, max_depth=20)
        self.train_xgboost(n_estimators=100, max_depth=6, learning_rate=0.1)
        
        # Generate visualizations
        self.plot_confusion_matrices()
        self.plot_roc_curves()
        self.plot_feature_importance()
        self.plot_model_comparison()
        
        # Save models
        self.save_models()
        
        # Generate report
        self.generate_report()
        
        logger.info("\n" + "="*70)
        logger.info("MODEL TRAINING COMPLETED! 🎉")
        logger.info("="*70)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Train phishing detection models')
    parser.add_argument('--features', type=str, required=True,
                       help='Path to features CSV file')
    
    args = parser.parse_args()
    
    # Run training
    trainer = PhishingModelTrainer(args.features)
    trainer.run_full_training()


if __name__ == "__main__":
    main()