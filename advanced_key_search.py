#!/usr/bin/env python3
"""
Advanced Local Key Discovery for INKBIRD Device
Comprehensive search through APK and potential key generation methods
"""

import os
import re
import json
import hashlib
import hmac
import base64
import tinytuya
from pathlib import Path

INKBIRD_IP = "192.168.1.170"
DEVICE_ID = "d8c80ceb0832"
MAC_ADDRESS = "D8:C8:0C:EB:08:32"
TUYA_APPKEY = "nyfyxycreykp7jp4e593"
TUYA_SECRET = "vupma4jwux4e7m3jry7sspcqhvw3gwet"

def search_apk_for_keys():
    """Search decompiled APK for potential local keys"""
    print("🔍 Searching APK for local keys...")
    
    potential_keys = set()
    key_contexts = []  # Store context where keys were found
    
    # Expanded patterns for finding keys
    patterns = [
        (r'localKey["\s]*[:=]["\s]*([a-fA-F0-9]{16})', 'localKey assignment'),
        (r'local_key["\s]*[:=]["\s]*([a-fA-F0-9]{16})', 'local_key assignment'),
        (r'deviceKey["\s]*[:=]["\s]*([a-fA-F0-9]{16})', 'deviceKey assignment'),
        (r'key["\s]*[:=]["\s]*([a-fA-F0-9]{16})', 'key assignment'),
        (r'"([a-fA-F0-9]{16})"', 'quoted hex string'),
        (r'[a-fA-F0-9]{32}', '32-char hex (might contain key)'),
        # Look for base64 encoded keys
        (r'"([A-Za-z0-9+/]{22}==)"', 'base64 16-byte'),
        (r'"([A-Za-z0-9+/]{24})"', 'base64 18-byte'),
    ]
    
    search_dirs = [
        "extracted/sources/com/inkbird/inkbirdapp",
        "extracted/sources/com/tuya",
        "extracted/resources"
    ]
    
    for search_dir in search_dirs:
        if not os.path.exists(search_dir):
            continue
            
        print(f"   📁 Searching {search_dir}...")
        
        for root, dirs, files in os.walk(search_dir):
            for file in files:
                if file.endswith(('.java', '.xml', '.json', '.txt', '.properties')):
                    file_path = os.path.join(root, file)
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            
                            for pattern, pattern_type in patterns:
                                matches = re.findall(pattern, content, re.IGNORECASE)
                                for match in matches:
                                    # Extract just the key part if it's a group match
                                    key_candidate = match if isinstance(match, str) else match[0] if match else ""
                                    
                                    # Filter for 16-character hex strings (typical Tuya local key length)
                                    if len(key_candidate) == 16 and re.match(r'^[a-fA-F0-9]+$', key_candidate):
                                        potential_keys.add(key_candidate.lower())
                                        key_contexts.append({
                                            'key': key_candidate.lower(),
                                            'file': file_path.replace('extracted/', ''),
                                            'type': pattern_type,
                                            'context': content[max(0, content.find(match)-50):content.find(match)+100]
                                        })
                                    elif len(key_candidate) == 32:
                                        # 32-char string might contain two 16-char keys
                                        for i in range(0, 32, 16):
                                            sub_key = key_candidate[i:i+16]
                                            if re.match(r'^[a-fA-F0-9]+$', sub_key):
                                                potential_keys.add(sub_key.lower())
                    except Exception as e:
                        continue
    
    # Save context for analysis
    with open('key_search_results.json', 'w') as f:
        json.dump(key_contexts, f, indent=2)
    
    print(f"   📊 Found {len(potential_keys)} unique potential keys")
    return list(potential_keys), key_contexts

def generate_algorithmic_keys():
    """Generate potential local keys using various algorithms"""
    print("🧮 Generating algorithmic local keys...")
    
    keys = set()
    
    # Common base strings for key generation
    bases = [
        DEVICE_ID,  # d8c80ceb0832
        MAC_ADDRESS.replace(":", "").lower(),  # d8c80ceb0832
        MAC_ADDRESS.replace(":", "").upper(),  # D8C80CEB0832
        "INKBIRD",
        "ISC-027BW",
        "ISC027BW",
        f"INKBIRD{DEVICE_ID}",
        TUYA_APPKEY,
        f"{TUYA_APPKEY}{DEVICE_ID}",
        "TuyaSmart",
        "SmartLife"
    ]
    
    # Algorithm 1: MD5 hashes (first 16 chars)
    print("   🔐 Testing MD5-based keys...")
    for base in bases:
        md5_key = hashlib.md5(base.encode()).hexdigest()[:16]
        keys.add(md5_key)
    
    # Algorithm 2: SHA1 hashes (first 16 chars)  
    print("   🔐 Testing SHA1-based keys...")
    for base in bases:
        sha1_key = hashlib.sha1(base.encode()).hexdigest()[:16]
        keys.add(sha1_key)
    
    # Algorithm 3: SHA256 hashes (first 16 chars)
    print("   🔐 Testing SHA256-based keys...")
    for base in bases:
        sha256_key = hashlib.sha256(base.encode()).hexdigest()[:16]
        keys.add(sha256_key)
    
    # Algorithm 4: HMAC with Tuya credentials
    print("   🔐 Testing HMAC-based keys...")
    for base in bases:
        try:
            hmac_key = hmac.new(TUYA_SECRET.encode(), base.encode(), hashlib.md5).hexdigest()[:16]
            keys.add(hmac_key)
            
            hmac_sha1 = hmac.new(TUYA_SECRET.encode(), base.encode(), hashlib.sha1).hexdigest()[:16]
            keys.add(hmac_sha1)
        except:
            pass
    
    # Algorithm 5: XOR patterns
    print("   🔐 Testing XOR-based keys...")
    device_bytes = bytes.fromhex(DEVICE_ID)
    for i in range(256):
        xor_result = bytes(b ^ i for b in device_bytes)
        if len(xor_result) >= 8:
            # Repeat to make 16 bytes
            repeated = (xor_result * 3)[:16]
            keys.add(repeated.hex()[:16])
    
    print(f"   📊 Generated {len(keys)} algorithmic keys")
    return list(keys)

def test_key_batch(keys, description):
    """Test a batch of keys efficiently"""
    print(f"\n🧪 Testing {len(keys)} {description}...")
    
    successful_keys = []
    
    for i, key in enumerate(keys):
        if i % 10 == 0:  # Progress indicator
            print(f"   [{i:3d}/{len(keys)}] Testing {key[:8]}...", end="")
        
        success, response = test_single_key(key)
        if success:
            print(f"\n   🎉 SUCCESS! Key: {key}")
            print(f"   📊 Response: {response}")
            successful_keys.append({'key': key, 'response': response})
            
            # Save immediately when found
            with open(f'successful_key_{key}.json', 'w') as f:
                json.dump({'key': key, 'response': response, 'device_id': DEVICE_ID}, f, indent=2)
            
            return key, response
        elif i % 10 == 9:
            print(" ❌")
    
    if not successful_keys:
        print("   ❌ No working keys found in this batch")
    
    return None, None

def test_single_key(local_key):
    """Test a single local key"""
    try:
        device = tinytuya.Device(
            dev_id=DEVICE_ID,
            address=INKBIRD_IP,
            local_key=local_key,
            version=3.3
        )
        device.set_socketTimeout(2)  # Quick timeout for batch testing
        
        result = device.status()
        
        if isinstance(result, dict):
            if 'Error' in result:
                error = result['Error']
                if 'decrypt' in error.lower() or 'key' in error.lower():
                    return False, "key_error"
                elif 'connect' in error.lower():
                    return False, "connection_error"
                else:
                    # Might be a successful connection with different response format
                    return True, result
            else:
                # No error field - likely success
                return True, result
        
        return False, "unknown_response"
        
    except Exception as e:
        return False, f"exception: {str(e)[:50]}"

def search_android_data_patterns():
    """Search for Android app data storage patterns"""
    print("📱 Searching for Android data patterns...")
    
    # Look for SharedPreferences patterns
    shared_prefs_patterns = [
        r'getSharedPreferences\(["\']([^"\']+)["\']',
        r'putString\(["\']([^"\']*key[^"\']*)["\']',
        r'getString\(["\']([^"\']*key[^"\']*)["\']',
    ]
    
    database_patterns = [
        r'DATABASE_NAME["\s]*=["\s]*["\']([^"\']+)["\']',
        r'openOrCreateDatabase\(["\']([^"\']+)["\']',
    ]
    
    # Search through app code
    patterns_found = {}
    
    for root, dirs, files in os.walk("extracted/sources/com/inkbird/inkbirdapp"):
        for file in files:
            if file.endswith('.java'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        
                        for pattern in shared_prefs_patterns + database_patterns:
                            matches = re.findall(pattern, content)
                            for match in matches:
                                if match not in patterns_found:
                                    patterns_found[match] = []
                                patterns_found[match].append(file_path.replace('extracted/', ''))
                                
                except:
                    continue
    
    print(f"   📊 Found {len(patterns_found)} data storage patterns:")
    for pattern, files in patterns_found.items():
        print(f"      '{pattern}' in {len(files)} files")
    
    return patterns_found

def comprehensive_key_discovery():
    """Run comprehensive local key discovery"""
    print("🚀 Comprehensive Local Key Discovery")
    print("=" * 60)
    
    all_results = {}
    
    # Method 1: Search APK files
    print("\n🔍 METHOD 1: APK File Search")
    apk_keys, key_contexts = search_apk_for_keys()
    all_results['apk_search'] = {'keys': apk_keys, 'contexts': key_contexts}
    
    if apk_keys:
        print(f"📊 Testing {len(apk_keys)} keys found in APK...")
        for key in apk_keys[:20]:  # Test first 20 APK keys
            success, response = test_single_key(key)
            if success:
                print(f"🎉 SUCCESS with APK key: {key}")
                return key, response
    
    # Method 2: Algorithmic generation
    print("\n🧮 METHOD 2: Algorithmic Key Generation")
    algo_keys = generate_algorithmic_keys()
    all_results['algorithmic'] = {'keys': algo_keys}
    
    key, response = test_key_batch(algo_keys, "algorithmic keys")
    if key:
        return key, response
    
    # Method 3: Android data patterns
    print("\n📱 METHOD 3: Android Data Pattern Analysis")
    data_patterns = search_android_data_patterns()
    all_results['data_patterns'] = data_patterns
    
    # Save all results for analysis
    with open('comprehensive_key_search.json', 'w') as f:
        json.dump(all_results, f, indent=2)
    
    return None, None

if __name__ == "__main__":
    print("🔑 INKBIRD Advanced Local Key Discovery")
    print("=" * 50)
    
    # Quick device connectivity check
    print(f"🔍 Testing device connectivity...")
    success, response = test_single_key("1234567890123456")  # Test key to verify connectivity
    if "exception" in str(response).lower() and "connect" in str(response).lower():
        print("❌ Device connection issue. Check if device is on and reachable.")
        exit(1)
    else:
        print("✅ Device is responding to protocol")
    
    # Run comprehensive search
    key, response = comprehensive_key_discovery()
    
    if key:
        print(f"\n🎉 LOCAL KEY FOUND!")
        print(f"🔑 Key: {key}")
        print(f"📊 Response: {json.dumps(response, indent=2)}")
        print(f"\n🚀 Ready for Phase 4: Implementation!")
    else:
        print(f"\n❌ Local key not found with current methods")
        print(f"\n💡 Next steps:")
        print("1. Use Charles Proxy to intercept INKBIRD app traffic")
        print("2. Check physical device or app settings for pairing info")
        print("3. Try monitoring network traffic during app connection")
        print("4. Consider firmware extraction techniques")