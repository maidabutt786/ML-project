#!/usr/bin/env python3
"""
Test script to verify models are working correctly
"""

import sys
import os

# Add models directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'models'))

from train_model import YourFitAIModel

def test_models():
    """Test model loading and prediction"""
    print("Testing YourFit AI Models")
    print("=" * 50)
    
    # Initialize model
    model = YourFitAIModel()
    
    # Test loading models
    print("\n1. Testing model loading...")
    if model.load_models():
        print("✓ Models loaded successfully!")
    else:
        print("✗ Failed to load models. Attempting to train new models...")
        if model.train_all_models():
            print("✓ Models trained successfully!")
            if model.save_models():
                print("✓ Models saved successfully!")
            else:
                print("✗ Failed to save models!")
                return False
        else:
            print("✗ Failed to train models!")
            return False
    
    # Test prediction for female
    print("\n2. Testing female model prediction...")
    test_data_female = {
        'height': 'Short',
        'body_shape': 'Pear',
        'leg_ratio': 'Short',
        'shoulder': 'Narrow',
        'torso': 'Long',
        'occasion': 'Casual',
        'gender': 'female'
    }
    
    result = model.predict(**test_data_female)
    if result:
        print(f"✓ Female prediction successful!")
        print(f"  Recommendations: {result['recommendations']}")
        print(f"  Confidences: {result['confidences']}")
        print(f"  Average Confidence: {result['avg_confidence']}%")
    else:
        print("✗ Female prediction failed!")
        return False
    
    # Test prediction for male
    print("\n3. Testing male model prediction...")
    test_data_male = {
        'height': 'Medium',
        'body_shape': 'Rectangle',
        'leg_ratio': 'Medium',
        'shoulder': 'Narrow',
        'torso': 'Short',
        'occasion': 'Work',
        'gender': 'male'
    }
    
    result = model.predict(**test_data_male)
    if result:
        print(f"✓ Male prediction successful!")
        print(f"  Recommendations: {result['recommendations']}")
        print(f"  Confidences: {result['confidences']}")
        print(f"  Average Confidence: {result['avg_confidence']}%")
    else:
        print("✗ Male prediction failed!")
        return False
    
    print("\n" + "=" * 50)
    print("All tests passed! ✓")
    return True

if __name__ == "__main__":
    success = test_models()
    sys.exit(0 if success else 1)
