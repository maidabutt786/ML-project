#!/usr/bin/env python3
"""
YourFit AI - Application Test Script
Tests core functionality of the application
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'models'))

from models.train_model import YourFitAIModel
import requests
import json
import time

def test_ml_model():
    """Test the machine learning model"""
    print("=" * 50)
    print("TESTING MACHINE LEARNING MODEL")
    print("=" * 50)
    
    # Initialize model
    model = YourFitAIModel()
    
    # Load models
    try:
        success = model.load_models()
        print(f"✅ Model loading: {'SUCCESS' if success else 'FAILED'}")
        
        if not success:
            print("Training new models...")
            if model.train_all_models():
                model.save_models()
                print("✅ Model training: SUCCESS")
            else:
                print("❌ Model training: FAILED")
                return False
    except Exception as e:
        print(f"❌ Model loading error: {e}")
        return False
    
    # Test predictions
    test_cases = [
        {
            'name': 'Female Short Pear',
            'height': 'Short',
            'body_shape': 'Pear', 
            'leg_ratio': 'Short',
            'shoulder': 'Narrow',
            'torso': 'Long',
            'gender': 'female'
        },
        {
            'name': 'Male Tall Rectangle',
            'height': 'Tall',
            'body_shape': 'Rectangle',
            'leg_ratio': 'Long', 
            'shoulder': 'Narrow',
            'torso': 'Short',
            'gender': 'male'
        }
    ]
    
    for test_case in test_cases:
        try:
            result = model.predict(
                height=test_case['height'],
                body_shape=test_case['body_shape'],
                leg_ratio=test_case['leg_ratio'],
                shoulder=test_case['shoulder'],
                torso=test_case['torso'],
                gender=test_case['gender']
            )
            
            if result:
                print(f"✅ {test_case['name']}: {result['recommendation']} ({result['confidence']}%)")
            else:
                print(f"❌ {test_case['name']}: Prediction failed")
                
        except Exception as e:
            print(f"❌ {test_case['name']}: Error - {e}")
    
    return True

def test_api_endpoints(base_url="http://localhost:5000"):
    """Test API endpoints"""
    print("\n" + "=" * 50)
    print("TESTING API ENDPOINTS")
    print("=" * 50)
    
    # Test health endpoint
    try:
        response = requests.get(f"{base_url}/api/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check: {data['status']}")
            print(f"   ML models loaded: {data['ml_models_loaded']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    # Test prediction endpoint
    test_prediction = {
        "height": "Medium",
        "body_shape": "Hourglass",
        "leg_ratio": "Medium",
        "shoulder": "Medium", 
        "torso": "Medium",
        "gender": "female"
    }
    
    try:
        response = requests.post(
            f"{base_url}/api/predict",
            headers={'Content-Type': 'application/json'},
            data=json.dumps(test_prediction),
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Prediction API: {data['recommendation']}")
            print(f"   Confidence: {data['confidence']}%")
        else:
            print(f"❌ Prediction API failed: {response.status_code}")
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"❌ Prediction API error: {e}")
    
    return True

def test_file_structure():
    """Test if all required files exist"""
    print("\n" + "=" * 50)
    print("TESTING FILE STRUCTURE")
    print("=" * 50)
    
    required_files = [
        'backend/app.py',
        'data/female_dataset.csv',
        'data/male_dataset.csv',
        'models/train_model.py',
        'templates/index.html',
        'templates/dashboard.html',
        'templates/base.html',
        'static/css/style.css',
        'static/js/app.js',
        'requirements.txt',
        'README.md'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n❌ Missing files: {len(missing_files)}")
        return False
    else:
        print(f"\n✅ All files present: {len(required_files)}")
        return True

def main():
    """Main test function"""
    print("🚀 YourFit AI - Application Testing")
    print("📅 Test Date:", time.strftime("%Y-%m-%d %H:%M:%S"))
    
    # Test file structure
    file_test = test_file_structure()
    
    # Test ML model
    ml_test = test_ml_model()
    
    # Test API (requires Flask app to be running)
    print(f"\n⚠️  To test APIs, make sure Flask app is running:")
    print(f"   cd backend && python app.py")
    print(f"\nThen run: python test_app.py --api")
    
    # Summary
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"📁 File Structure: {'✅ PASS' if file_test else '❌ FAIL'}")
    print(f"🤖 ML Model: {'✅ PASS' if ml_test else '❌ FAIL'}")
    
    if "--api" in sys.argv:
        print("🌐 Testing API endpoints...")
        api_test = test_api_endpoints()
        print(f"🔌 API Endpoints: {'✅ PASS' if api_test else '❌ FAIL'}")
    
    print("\n🎉 Testing completed!")

if __name__ == "__main__":
    main()