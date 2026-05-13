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
        categorical_features = ['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso', 'Occasion']
        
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
        
        # Separate features and target - now including Occasion
        X = encoded_df[['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso', 'Occasion']]
        
        # For multiple recommendations, we'll train separate models for each recommendation slot
        models = {}
        for rec_num in [1, 2, 3]:
            y = encoded_df[f'Recommendation{rec_num}']
            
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
            
            print(f"{gender.title()} Model {rec_num} Performance:")
            print(f"Accuracy: {accuracy:.3f}")
            print(f"Training samples: {len(X_train)}")
            print(f"Testing samples: {len(X_test)}")
            
            models[f'rec{rec_num}'] = model
        
        return models
    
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
    
    def predict(self, height, body_shape, leg_ratio, shoulder, torso, occasion, gender):
        """Predict dress recommendation for given body measurements"""
        try:
            # Select appropriate models and encoders
            if gender.lower() == 'female':
                models = self.female_model
                encoders = self.female_encoders
            else:
                models = self.male_model
                encoders = self.male_encoders
            
            # Encode input features
            encoded_features = []
            feature_names = ['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso', 'Occasion']
            input_values = [height, body_shape, leg_ratio, shoulder, torso, occasion]
            
            for i, (feature, value) in enumerate(zip(feature_names, input_values)):
                try:
                    encoded_value = encoders[feature].transform([value])[0]
                    encoded_features.append(encoded_value)
                except ValueError:
                    # Handle unseen categories
                    encoded_features.append(0)  # Default encoding
            
            # Make predictions for all three recommendation slots
            recommendations = []
            confidences = []
            
            for rec_num in [1, 2, 3]:
                model = models[f'rec{rec_num}']
                prediction = model.predict([encoded_features])
                probabilities = model.predict_proba([encoded_features])
                confidence = max(probabilities[0]) * 100
                
                recommendations.append(prediction[0])
                confidences.append(round(confidence, 2))
            
            return {
                'recommendations': recommendations,
                'confidences': confidences,
                'avg_confidence': round(sum(confidences) / len(confidences), 2)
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
            occasion='Casual',
            gender='female'
        )
        print(f"Test prediction: {test_prediction}")
        
        print("\nTraining completed successfully!")
    else:
        print("Training failed!")

if __name__ == "__main__":
    main()