#!/usr/bin/env python3
"""
YourFit AI - Machine Learning Training Script
Trains models to recommend Pakistani dress styles based on body measurements
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os

class YourFitAIModel:
    def __init__(self):
        self.male_model = None
        self.female_model = None
        self.male_encoders = {}
        self.female_encoders = {}
        
    def load_data(self):
        """Load datasets for male and female body measurements"""
        try:
            # Load female dataset
            female_df = pd.read_csv('../data/female_dataset.csv')
            print(f"Loaded female dataset: {female_df.shape}")
            
            # Load male dataset  
            male_df = pd.read_csv('../data/male_dataset.csv')
            print(f"Loaded male dataset: {male_df.shape}")
            
            return female_df, male_df
        except Exception as e:
            print(f"Error loading data: {e}")
            return None, None
    
    def encode_features(self, df, gender):
        """Encode categorical features to numerical values"""
        encoders = {}
        encoded_df = df.copy()
        
        # Features to encode
        categorical_features = ['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso']
        
        for feature in categorical_features:
            encoder = LabelEncoder()
            encoded_df[feature] = encoder.fit_transform(df[feature])
            encoders[feature] = encoder
        
        # Store encoders
        if gender == 'female':
            self.female_encoders = encoders
        else:
            self.male_encoders = encoders
            
        return encoded_df, encoders
    
    def train_model(self, df, gender):
        """Train Random Forest model for dress recommendations"""
        # Encode features
        encoded_df, encoders = self.encode_features(df, gender)
        
        # Separate features and target
        X = encoded_df[['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso']]
        y = encoded_df['Recommendation']
        
        # Split data (remove stratify due to single samples per class)
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Train Random Forest model
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            min_samples_split=2,
            min_samples_leaf=1
        )
        
        model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n{gender.title()} Model Performance:")
        print(f"Accuracy: {accuracy:.3f}")
        print(f"Training samples: {len(X_train)}")
        print(f"Testing samples: {len(X_test)}")
        
        return model
    
    def train_all_models(self):
        """Train models for both male and female predictions"""
        # Load data
        female_df, male_df = self.load_data()
        
        if female_df is None or male_df is None:
            print("Failed to load datasets")
            return False
        
        print("Training Female Model...")
        self.female_model = self.train_model(female_df, 'female')
        
        print("\nTraining Male Model...")
        self.male_model = self.train_model(male_df, 'male')
        
        return True
    
    def save_models(self):
        """Save trained models and encoders"""
        try:
            os.makedirs('../models/saved_models', exist_ok=True)
            
            # Save models
            joblib.dump(self.female_model, '../models/saved_models/female_model.pkl')
            joblib.dump(self.male_model, '../models/saved_models/male_model.pkl')
            
            # Save encoders
            joblib.dump(self.female_encoders, '../models/saved_models/female_encoders.pkl')
            joblib.dump(self.male_encoders, '../models/saved_models/male_encoders.pkl')
            
            print("Models and encoders saved successfully!")
            return True
        except Exception as e:
            print(f"Error saving models: {e}")
            return False
    
    def load_models(self):
        """Load pre-trained models and encoders"""
        try:
            self.female_model = joblib.load('../models/saved_models/female_model.pkl')
            self.male_model = joblib.load('../models/saved_models/male_model.pkl')
            self.female_encoders = joblib.load('../models/saved_models/female_encoders.pkl')
            self.male_encoders = joblib.load('../models/saved_models/male_encoders.pkl')
            
            print("Models and encoders loaded successfully!")
            return True
        except Exception as e:
            print(f"Error loading models: {e}")
            return False
    
    def predict(self, height, body_shape, leg_ratio, shoulder, torso, gender):
        """Predict dress recommendation for given body measurements"""
        try:
            # Select appropriate model and encoders
            if gender.lower() == 'female':
                model = self.female_model
                encoders = self.female_encoders
            else:
                model = self.male_model
                encoders = self.male_encoders
            
            # Encode input features
            encoded_features = []
            feature_names = ['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso']
            input_values = [height, body_shape, leg_ratio, shoulder, torso]
            
            for i, (feature, value) in enumerate(zip(feature_names, input_values)):
                try:
                    encoded_value = encoders[feature].transform([value])[0]
                    encoded_features.append(encoded_value)
                except ValueError:
                    # Handle unseen categories
                    encoded_features.append(0)  # Default encoding
            
            # Make prediction
            prediction = model.predict([encoded_features])
            
            # Get prediction confidence
            probabilities = model.predict_proba([encoded_features])
            confidence = max(probabilities[0]) * 100
            
            return {
                'recommendation': prediction[0],
                'confidence': round(confidence, 2)
            }
            
        except Exception as e:
            print(f"Error making prediction: {e}")
            return None

def main():
    """Main training function"""
    print("YourFit AI - Training Models")
    print("=" * 40)
    
    # Initialize model trainer
    trainer = YourFitAIModel()
    
    # Train models
    if trainer.train_all_models():
        # Save models
        trainer.save_models()
        
        # Test prediction
        print("\nTesting predictions...")
        test_prediction = trainer.predict(
            height='Short',
            body_shape='Pear',
            leg_ratio='Short', 
            shoulder='Narrow',
            torso='Long',
            gender='female'
        )
        print(f"Test prediction: {test_prediction}")
        
        print("\nTraining completed successfully!")
    else:
        print("Training failed!")

if __name__ == "__main__":
    main()