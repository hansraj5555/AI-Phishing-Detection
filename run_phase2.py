"""
Phase 2 Runner: Model Training and Evaluation
Complete pipeline for training phishing detection models
"""

import sys
from pathlib import Path
import logging
from datetime import datetime

sys.path.append(str(Path(__file__).parent))

from model_trainer import PhishingModelTrainer

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Phase2Pipeline:
    """Complete Phase 2 execution pipeline"""
    
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def find_latest_features(self):
        """Find the most recent features CSV file"""
        processed_dir = Path('data/processed')
        
        if not processed_dir.exists():
            raise FileNotFoundError("data/processed directory not found. Run Phase 1 first!")
        
        feature_files = list(processed_dir.glob('features_*.csv'))
        
        if not feature_files:
            raise FileNotFoundError("No feature files found. Run Phase 1 first!")
        
        # Get most recent file
        latest_file = max(feature_files, key=lambda p: p.stat().st_mtime)
        logger.info(f"Using features from: {latest_file.name}")
        
        return latest_file
    
    def run_training(self, features_csv=None, tune=False):
        """
        Run model training pipeline
        
        Args:
            features_csv: Path to features CSV (auto-detect if None)
            tune: Whether to run hyperparameter tuning
        """
        logger.info("\n" + "="*70)
        logger.info("STARTING PHASE 2: MODEL TRAINING & EVALUATION")
        logger.info("="*70)
        logger.info(f"Timestamp: {self.timestamp}")
        
        start_time = datetime.now()
        
        try:
            # Find features file
            if features_csv is None:
                features_csv = self.find_latest_features()
            else:
                features_csv = Path(features_csv)
            
            # Train models
            logger.info("\n" + "="*70)
            logger.info("STEP 1: BASELINE MODEL TRAINING")
            logger.info("="*70)
            
            trainer = PhishingModelTrainer(str(features_csv))
            trainer.run_full_training()
            
            # Hyperparameter tuning (optional)
            if tune:
                logger.info("\n" + "="*70)
                logger.info("STEP 2: HYPERPARAMETER TUNING")
                logger.info("="*70)
                
                from hyperparameter_tuning import HyperparameterTuner
                
                tuner = HyperparameterTuner(
                    trainer.X_train, trainer.y_train,
                    trainer.X_test, trainer.y_test
                )
                
                rf_model, rf_params = tuner.tune_random_forest(method='random')
                xgb_model, xgb_params = tuner.tune_xgboost(method='random')
                
                tuner.save_best_models(rf_model, xgb_model, rf_params, xgb_params)
            
            # Summary
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info("\n" + "="*70)
            logger.info("PHASE 2 COMPLETED SUCCESSFULLY! 🎉")
            logger.info("="*70)
            logger.info(f"Duration: {duration:.2f} seconds")
            logger.info(f"\nOutput files:")
            logger.info(f"  Models: models/")
            logger.info(f"  Reports: reports/training_report.txt")
            logger.info(f"  Figures: reports/figures/")
            logger.info("\nNext Steps:")
            logger.info("  1. Review training report in reports/training_report.txt")
            logger.info("  2. Check visualizations in reports/figures/")
            logger.info("  3. Proceed to Phase 3: API Development")
            logger.info("="*70)
            
            return {
                'duration': duration,
                'models': trainer.models,
                'results': trainer.results
            }
            
        except Exception as e:
            logger.error(f"\n✗ Pipeline failed: {e}", exc_info=True)
            raise


def main():
    """Main execution with CLI arguments"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Phase 2: Model Training & Evaluation Pipeline'
    )
    parser.add_argument(
        '--features',
        type=str,
        help='Path to features CSV file (auto-detect if not provided)'
    )
    parser.add_argument(
        '--tune',
        action='store_true',
        help='Run hyperparameter tuning (slower but better results)'
    )
    
    args = parser.parse_args()
    
    # Run pipeline
    pipeline = Phase2Pipeline()
    results = pipeline.run_training(
        features_csv=args.features,
        tune=args.tune
    )
    
    print("\n✓ Phase 2 completed successfully!")


if __name__ == "__main__":
    main()# Test set performance