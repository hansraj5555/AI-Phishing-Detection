"""
Quick speed test for feature extraction
"""

import time
from feature_extractor import URLFeatureExtractor

# Test URLs
test_urls = [
    "https://www.google.com",
    "http://phishing-site.com/login",
    "http://192.168.1.1/admin.php",
    "https://secure-paypal-verify.com/update",
    "https://github.com/user/repo",
]

print("="*60)
print("FEATURE EXTRACTION SPEED TEST")
print("="*60)

# Test 1: Fast mode (no network features)
print("\n🚀 Test 1: FAST MODE (network features disabled)")
print("-"*60)
extractor_fast = URLFeatureExtractor(enable_network_features=False)

start = time.time()
for url in test_urls:
    features = extractor_fast.extract_all_features(url)
    print(f"✓ {url[:50]:<50} | Features: {len(features)}")
fast_time = time.time() - start

print(f"\n⏱️  Total time: {fast_time:.2f} seconds")
print(f"⏱️  Average: {fast_time/len(test_urls):.2f} seconds/URL")

# Test 2: Full mode (with network features) - Optional
print("\n\n🐌 Test 2: FULL MODE (network features enabled)")
print("-"*60)
print("⚠️  This will be MUCH slower (skipping for speed test)")
print("   Uncomment below to test full mode:")
print()
print("   extractor_full = URLFeatureExtractor(enable_network_features=True)")
print("   for url in test_urls:")
print("       features = extractor_full.extract_all_features(url)")

# Show feature comparison
print("\n\n📊 FEATURE COMPARISON")
print("="*60)
features_fast = extractor_fast.extract_all_features(test_urls[0])
print(f"\nURL: {test_urls[0]}")
print(f"\nFeatures extracted: {len(features_fast)}")
print("\nSample features:")
for key, value in list(features_fast.items())[:15]:
    print(f"  {key:30s}: {value}")

# Check network features are disabled
network_features = ['domain_age_days', 'domain_age_months', 
                   'domain_registration_length', 'has_dns_record', 'ssl_age_days']
print("\n\nNetwork features (should be -1 in fast mode):")
for feat in network_features:
    value = features_fast.get(feat, 'missing')
    status = "✓ Disabled" if value == -1 else "⚠️  Enabled"
    print(f"  {feat:30s}: {value:>5} {status}")

print("\n" + "="*60)
if all(features_fast.get(f) == -1 for f in network_features):
    print("✅ Fast mode working correctly!")
    print(f"✅ Speed: {fast_time/len(test_urls):.2f}s per URL")
else:
    print("⚠️  Warning: Some network features are still enabled")
print("="*60)