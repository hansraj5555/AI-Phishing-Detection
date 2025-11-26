"""
Data Collection Module for Phishing Detection System
Collects data from multiple sources: PhishTank, OpenPhish, Kaggle
"""

import pandas as pd
import requests
import time
import json
from pathlib import Path
from datetime import datetime
from tqdm import tqdm
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PhishingDataCollector:
    """Collects phishing URLs from multiple sources"""
    
    def __init__(self, output_dir='data/raw'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def collect_phishtank_data(self, api_key=None):
        """
        Collect data from PhishTank
        Get API key from: https://www.phishtank.com/api_register.php
        """
        logger.info("Collecting PhishTank data...")
        
        # Use the public JSON feed (no authentication needed)
        url = "http://data.phishtank.com/data/online-valid.json.gz"
        
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            if api_key:
                headers['User-Agent'] = f'phishtank/{api_key}'
            
            response = requests.get(url, headers=headers, timeout=60)
            response.raise_for_status()
            
            data = response.json()
            df = pd.DataFrame(data)
            
            # Extract relevant columns
            df = df[['url', 'phish_id', 'phish_detail_url', 'submission_time', 
                    'verified', 'verification_time', 'online', 'target']]
            
            df['label'] = 1  # Phishing
            df['source'] = 'phishtank'
            
            output_file = self.output_dir / f'phishtank_{datetime.now().strftime("%Y%m%d")}.csv'
            df.to_csv(output_file, index=False)
            
            logger.info(f"✓ Collected {len(df)} URLs from PhishTank")
            logger.info(f"✓ Saved to {output_file}")
            
            return df
            
        except Exception as e:
            logger.error(f"✗ Error collecting PhishTank data: {e}")
            return None
    
    def collect_openphish_data(self):
        """Collect data from OpenPhish"""
        logger.info("Collecting OpenPhish data...")
        
        url = "https://openphish.com/feed.txt"
        
        try:
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            urls = response.text.strip().split('\n')
            
            df = pd.DataFrame({
                'url': urls,
                'label': 1,  # Phishing
                'source': 'openphish',
                'collection_time': datetime.now()
            })
            
            output_file = self.output_dir / f'openphish_{datetime.now().strftime("%Y%m%d")}.csv'
            df.to_csv(output_file, index=False)
            
            logger.info(f"✓ Collected {len(df)} URLs from OpenPhish")
            logger.info(f"✓ Saved to {output_file}")
            
            return df
            
        except Exception as e:
            logger.error(f"✗ Error collecting OpenPhish data: {e}")
            return None
    
    def collect_legitimate_urls(self, top_sites_file=None):
        """
        Collect legitimate URLs from various sources
        You can use Alexa Top 1M, Tranco list, or similar
        """
        logger.info("Collecting legitimate URLs...")
        
        # Example: Top websites (you should expand this list)
        legitimate_domains = [
            'google.com', 'youtube.com', 'facebook.com', 'twitter.com',
            'instagram.com', 'linkedin.com', 'wikipedia.org', 'amazon.com',
            'reddit.com', 'netflix.com', 'microsoft.com', 'apple.com',
            'github.com', 'stackoverflow.com', 'medium.com', 'wordpress.com',
            'shopify.com', 'ebay.com', 'paypal.com', 'zoom.us'
        ]
        
        # Expand to include common paths
        urls = []
        for domain in legitimate_domains:
            urls.append(f'https://{domain}')
            urls.append(f'https://www.{domain}')
            urls.append(f'https://{domain}/login')
            urls.append(f'https://{domain}/about')
            urls.append(f'https://{domain}/contact')
        
        df = pd.DataFrame({
            'url': urls,
            'label': 0,  # Legitimate
            'source': 'curated',
            'collection_time': datetime.now()
        })
        
        output_file = self.output_dir / f'legitimate_{datetime.now().strftime("%Y%m%d")}.csv'
        df.to_csv(output_file, index=False)
        
        logger.info(f"✓ Collected {len(df)} legitimate URLs")
        logger.info(f"✓ Saved to {output_file}")
        
        return df
    
    def load_kaggle_dataset(self, kaggle_file_path):
        """
        Load Kaggle phishing dataset
        Download from: https://www.kaggle.com/datasets/shashwatwork/web-page-phishing-detection-dataset
        """
        logger.info("Loading Kaggle dataset...")
        
        try:
            df = pd.read_csv(kaggle_file_path)
            
            # Standardize column names (adjust based on your dataset)
            if 'url' not in df.columns and 'URL' in df.columns:
                df.rename(columns={'URL': 'url'}, inplace=True)
            
            if 'label' not in df.columns and 'Label' in df.columns:
                df.rename(columns={'Label': 'label'}, inplace=True)
            
            df['source'] = 'kaggle'
            
            logger.info(f"✓ Loaded {len(df)} URLs from Kaggle")
            
            return df
            
        except Exception as e:
            logger.error(f"✗ Error loading Kaggle dataset: {e}")
            return None
    
    def combine_datasets(self, datasets):
        """Combine all datasets and remove duplicates"""
        logger.info("Combining datasets...")
        
        # Filter out None datasets
        datasets = [df for df in datasets if df is not None]
        
        if not datasets:
            logger.error("No datasets to combine")
            return None
        
        # Combine
        combined = pd.concat(datasets, ignore_index=True)
        
        # Remove duplicates based on URL
        initial_count = len(combined)
        combined = combined.drop_duplicates(subset=['url'], keep='first')
        
        logger.info(f"✓ Combined dataset: {len(combined)} URLs (removed {initial_count - len(combined)} duplicates)")
        logger.info(f"  - Phishing: {(combined['label'] == 1).sum()}")
        logger.info(f"  - Legitimate: {(combined['label'] == 0).sum()}")
        
        # Save combined dataset
        output_file = self.output_dir / f'combined_dataset_{datetime.now().strftime("%Y%m%d")}.csv'
        combined.to_csv(output_file, index=False)
        logger.info(f"✓ Saved combined dataset to {output_file}")
        
        return combined


def main():
    """Main execution function"""
    collector = PhishingDataCollector()
    
    # Collect from all sources
    datasets = []
    
    # 1. PhishTank (optional: add your API key)
    phishtank_data = collector.collect_phishtank_data(api_key=None)
    if phishtank_data is not None:
        datasets.append(phishtank_data)
    
    # 2. OpenPhish
    openphish_data = collector.collect_openphish_data()
    if openphish_data is not None:
        datasets.append(openphish_data)
    
    # 3. Legitimate URLs
    legitimate_data = collector.collect_legitimate_urls()
    if legitimate_data is not None:
        datasets.append(legitimate_data)
    
    # 4. Kaggle (uncomment and provide path)
    # kaggle_data = collector.load_kaggle_dataset('path/to/kaggle_dataset.csv')
    # if kaggle_data is not None:
    #     datasets.append(kaggle_data)
    
    # Combine all datasets
    final_dataset = collector.combine_datasets(datasets)
    
    logger.info("=" * 60)
    logger.info("Data collection completed!")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()