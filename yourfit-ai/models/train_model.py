#!/usr/bin/env python3
"""
YourFit AI - Machine Learning Training Script
Trains multiple models to recommend Pakistani dress styles based on body measurements
Compares 4 different classifiers: Random Forest, Gradient Boosting, SVM, and KNN
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import joblib
import os
import json
import time

class YourFitAIModel:
    def __init__(self):
        self.male_model = None
        self.female_model = None
        self.male_encoders = {}
        self.female_encoders = {}
        self.performance_metrics = {}
        
        # Define all 4 classifiers
        self.classifiers = {
            'Random Forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                min_samples_split=2,
                min_samples_leaf=1
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                random_state=42
            ),
            'SVM': SVC(
                kernel='rbf',
                C=1.0,
                gamma='scale',
                probability=True,
                random_state=42
            ),
            'KNN': KNeighborsClassifier(
                n_neighbors=5,
                weights='distance',
                metric='euclidean'
            )
        }
        
    def load_data(self):
        """Load datasets for male and female body measurements"""
        try:
            import os
            # Use absolute path to avoid issues with working directory
            data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
            
            # Load female dataset
            female_path = os.path.join(data_dir, 'female_dataset.csv')
            female_df = pd.read_csv(female_path)
            print(f"Loaded female dataset: {female_df.shape}")
            
            # Load male dataset  
            male_path = os.path.join(data_dir, 'male_dataset.csv')
            male_df = pd.read_csv(male_path)
            print(f"Loaded male dataset: {male_df.shape}")
            
            return female_df, male_df
        except Exception as e:
            print(f"Error loading data: {e}")
            import traceback
            traceback.print_exc()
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
        """Train multiple classifiers and compare their performance"""
        # Encode features
        encoded_df, encoders = self.encode_features(df, gender)
        
        # Separate features and target
        X = encoded_df[['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso', 'Occasion']]
        
        # Store all models and their performance
        all_models = {}
        classifier_performance = {}
        
        print(f"\n{'='*60}")
        print(f"Training {gender.upper()} Models - Comparing 4 Classifiers")
        print(f"{'='*60}")
        
        # Train models for each recommendation slot
        for rec_num in [1, 2, 3]:
            y = encoded_df[f'Recommendation{rec_num}']
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            print(f"\nRecommendation Slot {rec_num}:")
            print(f"Training samples: {len(X_train)}, Testing samples: {len(X_test)}")
            print("-" * 60)
            
            best_model = None
            best_accuracy = 0
            best_classifier_name = ""
            
            # Train and evaluate each classifier
            for clf_name, clf in self.classifiers.items():
                start_time = time.time()
                
                # Train the model
                clf.fit(X_train, y_train)
                
                # Make predictions
                y_pred = clf.predict(X_test)
                
                # Calculate metrics
                accuracy = accuracy_score(y_test, y_pred)
                precision = precision_score(y_test, y_pred, average='weighted', zero_division=0)
                recall = recall_score(y_test, y_pred, average='weighted', zero_division=0)
                f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
                
                # Cross-validation score (skip if too few samples)
                try:
                    if len(X_train) >= 3:
                        cv_scores = cross_val_score(clf, X_train, y_train, cv=2, scoring='accuracy')
                        cv_mean = cv_scores.mean()
                    else:
                        cv_mean = accuracy  # Use test accuracy if CV not possible
                except:
                    cv_mean = accuracy  # Fallback to test accuracy
                
                training_time = time.time() - start_time
                
                # Store performance metrics
                key = f"{gender}_{clf_name}_rec{rec_num}"
                classifier_performance[key] = {
                    'accuracy': round(accuracy * 100, 2),
                    'precision': round(precision * 100, 2),
                    'recall': round(recall * 100, 2),
                    'f1_score': round(f1 * 100, 2),
                    'cv_score': round(cv_mean * 100, 2),
                    'training_time': round(training_time, 3)
                }
                
                # Print performance
                print(f"\n{clf_name}:")
                print(f"  Accuracy:  {accuracy*100:.2f}%")
                print(f"  Precision: {precision*100:.2f}%")
                print(f"  Recall:    {recall*100:.2f}%")
                print(f"  F1-Score:  {f1*100:.2f}%")
                print(f"  CV Score:  {cv_mean*100:.2f}%")
                print(f"  Time:      {training_time:.3f}s")
                
                # Track best model
                if accuracy > best_accuracy:
                    best_accuracy = accuracy
                    best_model = clf
                    best_classifier_name = clf_name
            
            print(f"\n✓ Best Classifier: {best_classifier_name} ({best_accuracy*100:.2f}%)")
            all_models[f'rec{rec_num}'] = best_model
        
        # Calculate average performance for each classifier
        print(f"\n{'='*60}")
        print(f"Average Performance Across All Recommendation Slots:")
        print(f"{'='*60}")
        
        for clf_name in self.classifiers.keys():
            metrics = [classifier_performance[k] for k in classifier_performance.keys() 
                      if gender in k and clf_name in k]
            
            if metrics:
                avg_accuracy = sum(m['accuracy'] for m in metrics) / len(metrics)
                avg_precision = sum(m['precision'] for m in metrics) / len(metrics)
                avg_recall = sum(m['recall'] for m in metrics) / len(metrics)
                avg_f1 = sum(m['f1_score'] for m in metrics) / len(metrics)
                avg_cv = sum(m['cv_score'] for m in metrics) / len(metrics)
                avg_time = sum(m['training_time'] for m in metrics) / len(metrics)
                
                print(f"\n{clf_name}:")
                print(f"  Avg Accuracy:  {avg_accuracy:.2f}%")
                print(f"  Avg Precision: {avg_precision:.2f}%")
                print(f"  Avg Recall:    {avg_recall:.2f}%")
                print(f"  Avg F1-Score:  {avg_f1:.2f}%")
                print(f"  Avg CV Score:  {avg_cv:.2f}%")
                print(f"  Avg Time:      {avg_time:.3f}s")
        
        # Store performance metrics
        self.performance_metrics[gender] = classifier_performance
        
        return all_models
    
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
        """Save trained models, encoders, and performance metrics"""
        try:
            import os
            model_dir = os.path.join(os.path.dirname(__file__), 'saved_models')
            os.makedirs(model_dir, exist_ok=True)
            
            # Save models
            joblib.dump(self.female_model, os.path.join(model_dir, 'female_model.pkl'))
            joblib.dump(self.male_model, os.path.join(model_dir, 'male_model.pkl'))
            
            # Save encoders
            joblib.dump(self.female_encoders, os.path.join(model_dir, 'female_encoders.pkl'))
            joblib.dump(self.male_encoders, os.path.join(model_dir, 'male_encoders.pkl'))
            
            # Save performance metrics as JSON
            with open(os.path.join(model_dir, 'performance_metrics.json'), 'w') as f:
                json.dump(self.performance_metrics, f, indent=4)
            
            print("\nModels, encoders, and performance metrics saved successfully!")
            return True
        except Exception as e:
            print(f"Error saving models: {e}")
            return False
    
    def load_models(self):
        """Load pre-trained models, encoders, and performance metrics"""
        try:
            import os
            model_dir = os.path.join(os.path.dirname(__file__), 'saved_models')
            
            female_model_path = os.path.join(model_dir, 'female_model.pkl')
            male_model_path = os.path.join(model_dir, 'male_model.pkl')
            female_encoders_path = os.path.join(model_dir, 'female_encoders.pkl')
            male_encoders_path = os.path.join(model_dir, 'male_encoders.pkl')
            metrics_path = os.path.join(model_dir, 'performance_metrics.json')
            
            # Check if files exist
            if not os.path.exists(female_model_path):
                print(f"Female model file not found at {female_model_path}")
                return False
            
            if not os.path.exists(male_model_path):
                print(f"Male model file not found at {male_model_path}")
                return False
            
            self.female_model = joblib.load(female_model_path)
            self.male_model = joblib.load(male_model_path)
            self.female_encoders = joblib.load(female_encoders_path)
            self.male_encoders = joblib.load(male_encoders_path)
            
            # Load performance metrics if available
            if os.path.exists(metrics_path):
                with open(metrics_path, 'r') as f:
                    self.performance_metrics = json.load(f)
            
            print("Models, encoders, and metrics loaded successfully!")
            return True
        except Exception as e:
            print(f"Error loading models: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def predict(self, height, body_shape, leg_ratio, shoulder, torso, occasion, gender):
        """Predict dress recommendation for given body measurements"""
        try:
            # Validate models exist
            if gender.lower() == 'female':
                models = self.female_model
                encoders = self.female_encoders
            else:
                models = self.male_model
                encoders = self.male_encoders
            
            if not models or not encoders:
                print(f"Models or encoders not loaded for {gender}")
                return None
            
            # Encode input features
            encoded_features = []
            feature_names = ['Height', 'BodyShape', 'LegRatio', 'Shoulder', 'Torso', 'Occasion']
            input_values = [height, body_shape, leg_ratio, shoulder, torso, occasion]
            
            for feature, value in zip(feature_names, input_values):
                try:
                    if feature not in encoders:
                        print(f"Encoder for {feature} not found")
                        return None
                    
                    try:
                        # Try to encode the value directly
                        encoded_value = encoders[feature].transform([str(value)])[0]
                        encoded_features.append(encoded_value)
                    except ValueError as ve:
                        # Handle unseen categories by using a default value
                        print(f"Unknown value '{value}' for feature '{feature}', using default")
                        # Get the classes the encoder knows about
                        known_classes = encoders[feature].classes_
                        if len(known_classes) > 0:
                            # Use the first (default) class encoding which is 0
                            encoded_features.append(0)
                        else:
                            print(f"No known classes for encoder {feature}")
                            return None
                except Exception as e:
                    print(f"Error encoding {feature}: {e}")
                    return None
            
            # Validate we have all features encoded
            if len(encoded_features) != len(feature_names):
                print(f"Encoded features count mismatch: {len(encoded_features)} vs {len(feature_names)}")
                return None
            
            # Make predictions for all three recommendation slots
            recommendations = []
            confidences = []
            
            for rec_num in [1, 2, 3]:
                rec_key = f'rec{rec_num}'
                if rec_key not in models:
                    print(f"Model for {rec_key} not found")
                    return None
                    
                model = models[rec_key]
                try:
                    prediction = model.predict([encoded_features])
                    probabilities = model.predict_proba([encoded_features])
                    confidence = max(probabilities[0]) * 100
                    
                    recommendations.append(str(prediction[0]))
                    confidences.append(round(float(confidence), 2))
                except Exception as e:
                    print(f"Error predicting with model {rec_key}: {e}")
                    return None
            
            return {
                'recommendations': recommendations,
                'confidences': confidences,
                'avg_confidence': round(sum(confidences) / len(confidences), 2)
            }
            
        except Exception as e:
            print(f"Error making prediction: {e}")
            import traceback
            traceback.print_exc()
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