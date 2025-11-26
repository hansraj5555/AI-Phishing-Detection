"""
Feature Engineering Pipeline
Processes datasets and extracts features for all URLs
"""

import pandas as pd
import numpy as np
from pathlib import Path
from tqdm import tqdm
from feature_extractor import URLFeatureExtractor
import logging
import multiprocessing as mp
from functools import partial
import joblib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeatureEngineeringPipeline:
    """Pipeline for batch feature extraction and preprocessing"""
    
    def __init__(self, n_jobs=-1, enable_network_features=False):
        """
        Args:
            n_jobs: Number of parallel jobs (-1 = all cores)
            enable_network_features: Enable slow WHOIS/DNS/SSL checks (default: False for speed)
        """
        self.extractor = URLFeatureExtractor(enable_network_features=enable_network_features)
        self.n_jobs = mp.cpu_count() if n_jobs == -1 else n_jobs
        self.enable_network_features = enable_network_features
        
    def extract_features_batch(self, urls, use_multiprocessing=True):
        """Extract features for a list of URLs"""
        if self.enable_network_features:
            logger.info(f"Extracting features for {len(urls)} URLs (with network features - slower)...")
        else:
            logger.info(f"Extracting features for {len(urls)} URLs (fast mode - network features disabled)...")
        
        # Create extractor with proper settings
        def extract_single_url(url):
            extractor = URLFeatureExtractor(enable_network_features=self.enable_network_features)
            return extractor.extract_all_features(url)
        
        if use_multiprocessing and len(urls) > 100:
            # Parallel processing for large datasets
            with mp.Pool(processes=self.n_jobs) as pool:
                features_list = list(tqdm(
                    pool.imap(extract_single_url, urls),
                    total=len(urls),
                    desc="Extracting features"
                ))
        else:
            # Sequential processing
            features_list = [
                extract_single_url(url) 
                for url in tqdm(urls, desc="Extracting features")
            ]
        
        return features_list
    
    def process_dataset(self, input_csv, output_csv=None, sample_size=None):
        """
        Process a complete dataset
        
        Args:
            input_csv: Path to input CSV with 'url' and 'label' columns
            output_csv: Path to save processed features
            sample_size: Optional, process only N samples for testing
        """
        logger.info(f"Loading dataset from {input_csv}")
        
        # Load data
        df = pd.read_csv(input_csv)
        
        if 'url' not in df.columns or 'label' not in df.columns:
            raise ValueError("Dataset must have 'url' and 'label' columns")
        
        # Sample if requested
        if sample_size:
            df = df.sample(n=min(sample_size, len(df)), random_state=42)
            logger.info(f"Processing sample of {len(df)} URLs")
        
        # Extract features
        urls = df['url'].tolist()
        features_list = self.extract_features_batch(urls)
        
        # Convert to DataFrame
        features_df = pd.DataFrame(features_list)
        
        # Add labels
        features_df['label'] = df['label'].values
        
        # Add original URL for reference
        features_df['url'] = df['url'].values
        
        # Save if output path provided
        if output_csv:
            output_path = Path(output_csv)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            features_df.to_csv(output_csv, index=False)
            logger.info(f"✓ Saved features to {output_csv}")
        
        return features_df
    
    def handle_missing_values(self, df):
        """Handle missing values in features"""
        logger.info("Handling missing values...")
        
        # Replace -1 (our placeholder) with appropriate values
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        numeric_cols = [col for col in numeric_cols if col not in ['label', 'url']]
        
        # Strategy: Replace -1 with median of valid values
        for col in numeric_cols:
            valid_values = df[df[col] != -1][col]
            if len(valid_values) > 0:
                median_val = valid_values.median()
                df[col] = df[col].replace(-1, median_val)
            else:
                df[col] = df[col].replace(-1, 0)
        
        return df
    
    def normalize_features(self, df):
        """Normalize features to 0-1 range"""
        from sklearn.preprocessing import MinMaxScaler
        
        logger.info("Normalizing features...")
        
        # Get feature columns (exclude label and url)
        feature_cols = [col for col in df.columns if col not in ['label', 'url']]
        
        scaler = MinMaxScaler()
        df[feature_cols] = scaler.fit_transform(df[feature_cols])
        
        # Save scaler for later use
        joblib.dump(scaler, 'models/feature_scaler.pkl')
        logger.info("✓ Saved scaler to models/feature_scaler.pkl")
        
        return df, scaler
    
    def get_feature_statistics(self, df):
        """Get statistical summary of features"""
        logger.info("\n" + "="*60)
        logger.info("FEATURE STATISTICS")
        logger.info("="*60)
        
        # Separate by label
        phishing_df = df[df['label'] == 1]
        legit_df = df[df['label'] == 0]
        
        feature_cols = [col for col in df.columns if col not in ['label', 'url']]
        
        stats = []
        for col in feature_cols:
            phishing_mean = phishing_df[col].mean()
            legit_mean = legit_df[col].mean()
            difference = abs(phishing_mean - legit_mean)
            
            stats.append({
                'feature': col,
                'phishing_mean': phishing_mean,
                'legitimate_mean': legit_mean,
                'difference': difference
            })
        
        stats_df = pd.DataFrame(stats)
        stats_df = stats_df.sort_values('difference', ascending=False)
        
        logger.info("\nTop 10 Most Discriminative Features:")
        print(stats_df.head(10).to_string(index=False))
        
        return stats_df
    
    def full_pipeline(self, input_csv, output_csv='data/processed/features.csv'):
        """
        Complete feature engineering pipeline
        """
        logger.info("Starting FULL feature engineering pipeline...")
        
        # Step 1: Extract features
        df = self.process_dataset(input_csv, output_csv=None)
        
        # Step 2: Handle missing values
        df = self.handle_missing_values(df)
        
        # Step 3: Get statistics (before normalization)
        stats = self.get_feature_statistics(df)
        
        # Step 4: Normalize features
        df, scaler = self.normalize_features(df)
        
        # Step 5: Save final dataset
        Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output_csv, index=False)
        
        logger.info(f"\n✓ Complete! Final dataset saved to {output_csv}")
        logger.info(f"  Total samples: {len(df)}")
        logger.info(f"  Phishing: {(df['label'] == 1).sum()}")
        logger.info(f"  Legitimate: {(df['label'] == 0).sum()}")
        logger.info(f"  Features: {len([col for col in df.columns if col not in ['label', 'url']])}")
        
        return df


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Feature Engineering Pipeline')
    parser.add_argument('--input', type=str, required=True, 
                       help='Input CSV file path')
    parser.add_argument('--output', type=str, 
                       default='data/processed/features.csv',
                       help='Output CSV file path')
    parser.add_argument('--sample', type=int, 
                       help='Sample size for testing')
    parser.add_argument('--jobs', type=int, default=-1,
                       help='Number of parallel jobs')
    parser.add_argument('--enable-network', action='store_true',
                       help='Enable slow network features (WHOIS, DNS, SSL)')
    
    args = parser.parse_args()
    
    # Run pipeline
    pipeline = FeatureEngineeringPipeline(
        n_jobs=args.jobs,
        enable_network_features=args.enable_network
    )
    
    if args.sample:
        df = pipeline.process_dataset(
            args.input, 
            output_csv=args.output,
            sample_size=args.sample
        )
    else:
        df = pipeline.full_pipeline(args.input, args.output)


if __name__ == "__main__":
    main()