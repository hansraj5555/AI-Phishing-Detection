"""
Phase 1 Testing & Validation Script
Quick test to verify all components work correctly
"""

import sys
from pathlib import Path
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Test imports
try:
    from data_collector import PhishingDataCollector
    from feature_extractor import URLFeatureExtractor
    from feature_pipeline import FeatureEngineeringPipeline
    logger.info("✓ All modules imported successfully")
except ImportError as e:
    logger.error(f"✗ Import failed: {e}")
    sys.exit(1)


class Phase1Tester:
    """Test suite for Phase 1 components"""
    
    def __init__(self):
        self.test_urls = [
            # Legitimate URLs
            ("https://www.google.com", 0),
            ("https://github.com/explore", 0),
            ("https://www.wikipedia.org/", 0),
            
            # Suspicious/Phishing-like URLs
            ("http://paypal-secure-login.com/verify", 1),
            ("http://192.168.1.1/login.php", 1),
            ("http://bit.ly/suspicious-link", 1),
            ("http://account-update-verify-secure.com/@redirect", 1),
        ]
        
    def test_feature_extractor(self):
        """Test feature extraction on sample URLs"""
        logger.info("\n" + "="*60)
        logger.info("TEST 1: Feature Extractor")
        logger.info("="*60)
        
        extractor = URLFeatureExtractor()
        
        for url, label in self.test_urls:
            try:
                features = extractor.extract_all_features(url)
                
                # Validate features
                assert isinstance(features, dict), "Features should be a dictionary"
                assert len(features) > 30, "Should extract 30+ features"
                assert 'url_length' in features, "Missing url_length feature"
                assert 'has_https' in features, "Missing has_https feature"
                
                logger.info(f"✓ {url[:50]:<50} | Features: {len(features)}")
                
            except Exception as e:
                logger.error(f"✗ Failed on {url}: {e}")
                return False
        
        logger.info("\n✓ Feature Extractor: PASSED")
        return True
    
    def test_data_collector(self):
        """Test data collection (without actual API calls)"""
        logger.info("\n" + "="*60)
        logger.info("TEST 2: Data Collector")
        logger.info("="*60)
        
        collector = PhishingDataCollector(output_dir='test_data')
        
        # Test legitimate URL collection (no API needed)
        try:
            df = collector.collect_legitimate_urls()
            
            assert df is not None, "Legitimate URL collection failed"
            assert len(df) > 0, "No URLs collected"
            assert 'url' in df.columns, "Missing 'url' column"
            assert 'label' in df.columns, "Missing 'label' column"
            
            logger.info(f"✓ Collected {len(df)} legitimate URLs")
            logger.info("✓ Data Collector: PASSED")
            
            return True
            
        except Exception as e:
            logger.error(f"✗ Data Collector failed: {e}")
            return False
    
    def test_feature_pipeline(self):
        """Test feature pipeline on small dataset"""
        logger.info("\n" + "="*60)
        logger.info("TEST 3: Feature Pipeline")
        logger.info("="*60)
        
        # Create test dataset
        test_data = pd.DataFrame({
            'url': [url for url, _ in self.test_urls],
            'label': [label for _, label in self.test_urls]
        })
        
        test_csv = Path('test_data/test_urls.csv')
        test_csv.parent.mkdir(parents=True, exist_ok=True)
        test_data.to_csv(test_csv, index=False)
        
        try:
            pipeline = FeatureEngineeringPipeline(n_jobs=1)
            
            # Extract features
            df = pipeline.process_dataset(
                str(test_csv),
                output_csv='test_data/test_features.csv'
            )
            
            assert df is not None, "Pipeline returned None"
            assert len(df) == len(self.test_urls), "Wrong number of rows"
            assert 'label' in df.columns, "Missing label column"
            
            # Check feature columns
            feature_cols = [col for col in df.columns if col not in ['url', 'label']]
            assert len(feature_cols) > 30, f"Only {len(feature_cols)} features extracted"
            
            logger.info(f"✓ Processed {len(df)} URLs")
            logger.info(f"✓ Extracted {len(feature_cols)} features")
            logger.info("✓ Feature Pipeline: PASSED")
            
            return True
            
        except Exception as e:
            logger.error(f"✗ Feature Pipeline failed: {e}")
            return False
    
    def test_feature_quality(self):
        """Test feature quality and validity"""
        logger.info("\n" + "="*60)
        logger.info("TEST 4: Feature Quality Check")
        logger.info("="*60)
        
        try:
            df = pd.read_csv('test_data/test_features.csv')
            
            # Check for missing values
            missing = df.isnull().sum().sum()
            logger.info(f"  Missing values: {missing}")
            
            # Check feature ranges
            feature_cols = [col for col in df.columns if col not in ['url', 'label']]
            
            issues = []
            for col in feature_cols:
                if df[col].dtype in ['float64', 'int64']:
                    if df[col].max() > 1e6:
                        issues.append(f"{col}: Very large values (max={df[col].max()})")
            
            if issues:
                logger.warning("  Feature issues found:")
                for issue in issues[:5]:  # Show first 5
                    logger.warning(f"    - {issue}")
            else:
                logger.info("  ✓ All features in valid ranges")
            
            # Check discriminative power
            phishing = df[df['label'] == 1]
            legit = df[df['label'] == 0]
            
            if len(phishing) > 0 and len(legit) > 0:
                discriminative = []
                for col in feature_cols[:10]:  # Check first 10
                    if df[col].dtype in ['float64', 'int64']:
                        diff = abs(phishing[col].mean() - legit[col].mean())
                        if diff > 0.1:
                            discriminative.append(col)
                
                logger.info(f"  ✓ Found {len(discriminative)} discriminative features (sample)")
            
            logger.info("✓ Feature Quality: PASSED")
            return True
            
        except Exception as e:
            logger.error(f"✗ Quality check failed: {e}")
            return False
    
    def test_dependency_versions(self):
        """Check installed dependencies"""
        logger.info("\n" + "="*60)
        logger.info("TEST 5: Dependency Versions")
        logger.info("="*60)
        
        dependencies = [
            'pandas', 'numpy', 'sklearn', 'requests', 
            'bs4', 'whois', 'dns', 'tldextract'
        ]
        
        all_ok = True
        for dep in dependencies:
            try:
                module = __import__(dep)
                version = getattr(module, '__version__', 'unknown')
                logger.info(f"  ✓ {dep:20s} v{version}")
            except ImportError:
                logger.error(f"  ✗ {dep:20s} NOT INSTALLED")
                all_ok = False
        
        if all_ok:
            logger.info("✓ Dependencies: PASSED")
        else:
            logger.error("✗ Some dependencies missing")
        
        return all_ok
    
    def cleanup_test_files(self):
        """Clean up test files"""
        import shutil
        
        test_dir = Path('test_data')
        if test_dir.exists():
            shutil.rmtree(test_dir)
            logger.info("\n✓ Cleaned up test files")
    
    def run_all_tests(self):
        """Run complete test suite"""
        logger.info("\n" + "="*70)
        logger.info("PHASE 1 - COMPREHENSIVE TEST SUITE")
        logger.info("="*70)
        
        tests = [
            ("Dependency Check", self.test_dependency_versions),
            ("Feature Extractor", self.test_feature_extractor),
            ("Data Collector", self.test_data_collector),
            ("Feature Pipeline", self.test_feature_pipeline),
            ("Feature Quality", self.test_feature_quality),
        ]
        
        results = {}
        for test_name, test_func in tests:
            try:
                results[test_name] = test_func()
            except Exception as e:
                logger.error(f"\n✗ {test_name} crashed: {e}")
                results[test_name] = False
        
        # Summary
        logger.info("\n" + "="*70)
        logger.info("TEST SUMMARY")
        logger.info("="*70)
        
        passed = sum(results.values())
        total = len(results)
        
        for test_name, result in results.items():
            status = "✓ PASS" if result else "✗ FAIL"
            logger.info(f"  {test_name:30s} {status}")
        
        logger.info("-"*70)
        logger.info(f"  Total: {passed}/{total} tests passed")
        
        if passed == total:
            logger.info("\n🎉 ALL TESTS PASSED! Phase 1 is ready to use.")
            logger.info("\nNext steps:")
            logger.info("  1. Run: python run_phase1.py --sample 100")
            logger.info("  2. Review output in data/ and reports/")
            logger.info("  3. Proceed to Phase 2: Model Training")
        else:
            logger.error("\n⚠️  Some tests failed. Please fix issues before proceeding.")
        
        # Cleanup
        self.cleanup_test_files()
        
        return passed == total


def main():
    """Main test execution"""
    tester = Phase1Tester()
    success = tester.run_all_tests()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()