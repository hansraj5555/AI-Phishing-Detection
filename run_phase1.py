"""
Complete Phase 1 Runner
Executes entire data collection and feature engineering pipeline
"""

import sys
from pathlib import Path
import logging
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent))

from data_collector import PhishingDataCollector
from feature_pipeline import FeatureEngineeringPipeline
from eda_analysis import PhishingEDA

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Phase1Pipeline:
    """Complete Phase 1 execution pipeline"""
    
    def __init__(self):
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.data_dir = Path('data')
        self.raw_dir = self.data_dir / 'raw'
        self.processed_dir = self.data_dir / 'processed'
        
        # Create directories
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
    
    def step1_collect_data(self):
        """Step 1: Collect datasets"""
        logger.info("\n" + "="*70)
        logger.info("STEP 1: DATA COLLECTION")
        logger.info("="*70)
        
        collector = PhishingDataCollector(output_dir=str(self.raw_dir))
        
        datasets = []
        
        # Collect PhishTank
        phishtank = collector.collect_phishtank_data()
        if phishtank is not None:
            datasets.append(phishtank)
        
        # Collect OpenPhish
        openphish = collector.collect_openphish_data()
        if openphish is not None:
            datasets.append(openphish)
        
        # Collect legitimate URLs
        legitimate = collector.collect_legitimate_urls()
        if legitimate is not None:
            datasets.append(legitimate)
        
        # Combine datasets
        combined = collector.combine_datasets(datasets)
        
        # Find the actual combined dataset file (it uses date format YYYYMMDD)
        import glob
        combined_files = list(self.raw_dir.glob('combined_dataset_*.csv'))
        if combined_files:
            # Get the most recent file
            combined_path = max(combined_files, key=lambda p: p.stat().st_mtime)
            logger.info(f"✓ Using combined dataset: {combined_path.name}")
        else:
            logger.error("✗ No combined dataset found!")
            return None
        
        logger.info(f"\n✓ Step 1 Complete: {len(combined)} URLs collected")
        
        return combined_path
    
    def step2_extract_features(self, input_csv, sample_size=None, enable_network=False):
        """Step 2: Feature extraction"""
        logger.info("\n" + "="*70)
        logger.info("STEP 2: FEATURE EXTRACTION")
        logger.info("="*70)
        
        if not enable_network:
            logger.info("⚡ Fast mode: Network features (WHOIS/DNS/SSL) disabled for speed")
            logger.info("   Use --enable-network flag to enable (much slower)")
        
        output_csv = self.processed_dir / f'features_{self.timestamp}.csv'
        
        pipeline = FeatureEngineeringPipeline(
            n_jobs=-1,
            enable_network_features=enable_network
        )
        
        if sample_size:
            logger.info(f"Processing sample of {sample_size} URLs for testing...")
            df = pipeline.process_dataset(
                input_csv,
                output_csv=str(output_csv),
                sample_size=sample_size
            )
        else:
            logger.info("Processing full dataset...")
            df = pipeline.full_pipeline(
                str(input_csv),
                output_csv=str(output_csv)
            )
        
        logger.info(f"\n✓ Step 2 Complete: Features extracted and saved")
        
        return output_csv
    
    def step3_exploratory_analysis(self, features_csv):
        """Step 3: Exploratory Data Analysis"""
        logger.info("\n" + "="*70)
        logger.info("STEP 3: EXPLORATORY DATA ANALYSIS")
        logger.info("="*70)
        
        eda = PhishingEDA(str(features_csv))
        eda.run_full_analysis()
        
        logger.info(f"\n✓ Step 3 Complete: EDA visualizations generated")
    
    def run_full_pipeline(self, sample_size=None, skip_collection=False, 
                          existing_raw_csv=None):
        """
        Run complete Phase 1 pipeline
        
        Args:
            sample_size: Process only N samples (for testing)
            skip_collection: Skip data collection if you already have data
            existing_raw_csv: Path to existing raw dataset
        """
        logger.info("\n" + "="*70)
        logger.info("STARTING PHASE 1: DATA COLLECTION & FEATURE ENGINEERING")
        logger.info("="*70)
        logger.info(f"Timestamp: {self.timestamp}")
        
        start_time = datetime.now()
        
        try:
            # Step 1: Data Collection
            if skip_collection and existing_raw_csv:
                logger.info("\nSkipping data collection, using existing dataset...")
                raw_csv_path = Path(existing_raw_csv)
            else:
                raw_csv_path = self.step1_collect_data()
            
            # Step 2: Feature Extraction
            features_csv_path = self.step2_extract_features(
                raw_csv_path, 
                sample_size=sample_size
            )
            
            # Step 3: EDA
            self.step3_exploratory_analysis(features_csv_path)
            
            # Summary
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info("\n" + "="*70)
            logger.info("PHASE 1 COMPLETED SUCCESSFULLY! 🎉")
            logger.info("="*70)
            logger.info(f"Duration: {duration:.2f} seconds")
            logger.info(f"\nOutput files:")
            logger.info(f"  Raw data: {raw_csv_path}")
            logger.info(f"  Features: {features_csv_path}")
            logger.info(f"  Reports: reports/")
            logger.info("\nNext Steps:")
            logger.info("  1. Review EDA visualizations in reports/figures/")
            logger.info("  2. Proceed to Phase 2: Model Training")
            logger.info("="*70)
            
            return {
                'raw_csv': raw_csv_path,
                'features_csv': features_csv_path,
                'duration': duration
            }
            
        except Exception as e:
            logger.error(f"\n✗ Pipeline failed: {e}", exc_info=True)
            raise


def main():
    """Main execution with CLI arguments"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Phase 1: Data Collection & Feature Engineering Pipeline'
    )
    parser.add_argument(
        '--sample', 
        type=int, 
        help='Process only N samples (for testing)'
    )
    parser.add_argument(
        '--skip-collection', 
        action='store_true',
        help='Skip data collection step'
    )
    parser.add_argument(
        '--existing-data', 
        type=str,
        help='Path to existing raw CSV dataset'
    )
    
    args = parser.parse_args()
    
    # Validate arguments
    if args.skip_collection and not args.existing_data:
        parser.error("--skip-collection requires --existing-data")
    
    # Run pipeline
    pipeline = Phase1Pipeline()
    
    results = pipeline.run_full_pipeline(
        sample_size=args.sample,
        skip_collection=args.skip_collection,
        existing_raw_csv=args.existing_data
    )
    
    print("\n✓ Phase 1 completed successfully!")
    print(f"  Features saved to: {results['features_csv']}")


if __name__ == "__main__":
    main()