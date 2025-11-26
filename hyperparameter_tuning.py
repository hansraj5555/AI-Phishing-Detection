"""
Hyperparameter Tuning for Phishing Detection Models
Uses Grid Search and Random Search for optimization
"""

import pandas as pd
import numpy as np
import joblib
from pathlib import Path
import logging

from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
from sklearn.ensemble import RandomForestClassifier
import xgboost as xgb

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HyperparameterTuner:
    """Hyperparameter tuning for phishing detection models"""
    
    def __init__(self, X_train, y_train, X_test, y_test):
        self.X_train = X_train
        self.y_train = y_train
        self.X_test = X_test
        self.y_test = y_test
        
    def tune_random_forest(self, method='grid'):
        """
        Tune Random Forest hyperparameters
        
        Args:
            method: 'grid' for GridSearchCV or 'random' for RandomizedSearchCV
        """
        logger.info("\n" + "="*60)
        logger.info(f"TUNING RANDOM FOREST ({method.upper()} SEARCH)")
        logger.info("="*60)
        
        rf = RandomForestClassifier(random_state=42, n_jobs=-1, class_weight='balanced')
        
        if method == 'grid':
            # Grid search parameters (smaller grid for speed)
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [10, 20, 30, None],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4],
                'max_features': ['sqrt', 'log2']
            }
            
            search = GridSearchCV(
                rf, param_grid, 
                cv=5, 
                scoring='f1',
                n_jobs=-1,
                verbose=1
            )
        else:
            # Random search parameters (wider range)
            param_dist = {
                'n_estimators': [50, 100, 150, 200, 300],
                'max_depth': [10, 20, 30, 40, 50, None],
                'min_samples_split': [2, 5, 10, 15],
                'min_samples_leaf': [1, 2, 4, 6],
                'max_features': ['sqrt', 'log2', None]
            }
            
            search = RandomizedSearchCV(
                rf, param_dist,
                n_iter=20,
                cv=5,
                scoring='f1',
                n_jobs=-1,
                random_state=42,
                verbose=1
            )
        
        logger.info("Starting search...")
        search.fit(self.X_train, self.y_train)
        
        logger.info(f"\nBest parameters: {search.best_params_}")
        logger.info(f"Best CV F1-score: {search.best_score_:.4f}")
        
        # Test set performance
        test_score = search.score(self.X_test, self.y_test)
        logger.info(f"Test set F1-score: {test_score:.4f}")
        
        return search.best_estimator_, search.best_params_
    
    def tune_xgboost(self, method='grid'):
        """
        Tune XGBoost hyperparameters
        
        Args:
            method: 'grid' for GridSearchCV or 'random' for RandomizedSearchCV
        """
        logger.info("\n" + "="*60)
        logger.info(f"TUNING XGBOOST ({method.upper()} SEARCH)")
        logger.info("="*60)
        
        scale_pos_weight = sum(self.y_train == 0) / sum(self.y_train == 1)
        
        xgb_model = xgb.XGBClassifier(
            random_state=42,
            n_jobs=-1,
            scale_pos_weight=scale_pos_weight,
            eval_metric='logloss'
        )
        
        if method == 'grid':
            # Grid search parameters
            param_grid = {
                'n_estimators': [50, 100, 200],
                'max_depth': [3, 6, 9],
                'learning_rate': [0.01, 0.1, 0.3],
                'subsample': [0.8, 1.0],
                'colsample_bytree': [0.8, 1.0]
            }
            
            search = GridSearchCV(
                xgb_model, param_grid,
                cv=5,
                scoring='f1',
                n_jobs=-1,
                verbose=1
            )
        else:
            # Random search parameters
            param_dist = {
                'n_estimators': [50, 100, 150, 200, 300],
                'max_depth': [3, 5, 7, 9, 11],
                'learning_rate': [0.01, 0.05, 0.1, 0.2, 0.3],
                'subsample': [0.6, 0.8, 1.0],
                'colsample_bytree': [0.6, 0.8, 1.0],
                'gamma': [0, 0.1, 0.2, 0.3],
                'min_child_weight': [1, 3, 5]
            }
            
            search = RandomizedSearchCV(
                xgb_model, param_dist,
                n_iter=20,
                cv=5,
                scoring='f1',
                n_jobs=-1,
                random_state=42,
                verbose=1
            )
        
        logger.info("Starting search...")
        search.fit(self.X_train, self.y_train)
        
        logger.info(f"\nBest parameters: {search.best_params_}")
        logger.info(f"Best CV F1-score: {search.best_score_:.4f}")
        
        # Test set performance
        test_score = search.score(self.X_test, self.y_test)
        logger.info(f"Test set F1-score: {test_score:.4f}")
        
        return search.best_estimator_, search.best_params_
    
    def save_best_models(self, rf_model, xgb_model, rf_params, xgb_params):
        """Save tuned models"""
        output_dir = Path('models/tuned')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save models
        joblib.dump(rf_model, output_dir / 'random_forest_tuned.pkl')
        joblib.dump(xgb_model, output_dir / 'xgboost_tuned.pkl')
        
        # Save parameters
        import json
        with open(output_dir / 'best_params.json', 'w') as f:
            json.dump({
                'random_forest': rf_params,
                'xgboost': xgb_params
            }, f, indent=2)
        
        logger.info(f"\n✓ Saved tuned models to {output_dir}")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Hyperparameter tuning')
    parser.add_argument('--features', type=str, required=True,
                       help='Path to features CSV file')
    parser.add_argument('--method', type=str, default='random',
                       choices=['grid', 'random'],
                       help='Search method: grid or random')
    
    args = parser.parse_args()
    
    # Load data
    df = pd.read_csv(args.features)
    X = df.drop(['label', 'url'], axis=1, errors='ignore')
    y = df['label']
    
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Run tuning
    tuner = HyperparameterTuner(X_train, y_train, X_test, y_test)
    
    rf_model, rf_params = tuner.tune_random_forest(method=args.method)
    xgb_model, xgb_params = tuner.tune_xgboost(method=args.method)
    
    tuner.save_best_models(rf_model, xgb_model, rf_params, xgb_params)


if __name__ == "__main__":
    main()