#!/usr/bin/env python3
"""
YourFit AI - Flask Backend Application
Provides REST API for Pakistani dress style recommendations
"""

from flask import Flask, request, jsonify, session, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import os
import sys
import json
# bcrypt functionality handled by werkzeug
from datetime import datetime
import joblib

# Add models directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'models'))
from train_model import YourFitAIModel

app = Flask(__name__, template_folder='../templates', static_folder='../static')
app.config['SECRET_KEY'] = 'yourfit-ai-secret-key-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///yourfit_ai.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Initialize ML model
ml_model = YourFitAIModel()
models_initialized = False

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Recommendation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    height = db.Column(db.String(20), nullable=False)
    body_shape = db.Column(db.String(20), nullable=False)
    leg_ratio = db.Column(db.String(20), nullable=False)
    shoulder = db.Column(db.String(20), nullable=False)
    torso = db.Column(db.String(20), nullable=False)
    occasion = db.Column(db.String(20), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    recommendation1 = db.Column(db.String(100), nullable=False)
    recommendation2 = db.Column(db.String(100), nullable=False)
    recommendation3 = db.Column(db.String(100), nullable=False)
    confidence1 = db.Column(db.Float, nullable=False)
    confidence2 = db.Column(db.Float, nullable=False)
    confidence3 = db.Column(db.Float, nullable=False)
    avg_confidence = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def home():
    """Home page route"""
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    """Dashboard page route"""
    if 'user_id' not in session:
        return render_template('login.html')
    return render_template('dashboard.html')

@app.route('/performance')
def performance():
    """Model performance comparison page"""
    return render_template('performance.html')

@app.route('/api/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Validation
        required_fields = ['username', 'email', 'password', 'gender']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if user exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            gender=data['gender']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': 'User registered successfully', 'user_id': user.id}), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Username and password required'}), 400
        
        user = User.query.filter_by(username=data['username']).first()
        
        if user and user.check_password(data['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            session['gender'] = user.gender
            return jsonify({
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'gender': user.gender
                }
            }), 200
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/logout', methods=['POST'])
def logout():
    """User logout endpoint"""
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/api/predict', methods=['POST'])
def predict():
    """Dress recommendation prediction endpoint"""
    try:
        data = request.get_json()
        
        # Validation
        required_fields = ['height', 'body_shape', 'leg_ratio', 'shoulder', 'torso', 'occasion', 'gender']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if models are loaded
        if ml_model.female_model is None or ml_model.male_model is None:
            print("Models not loaded, attempting to load...")
            if not ml_model.load_models():
                return jsonify({'error': 'ML models not available. Please try again later.'}), 503
        
        # Make prediction
        result = ml_model.predict(
            height=data['height'],
            body_shape=data['body_shape'],
            leg_ratio=data['leg_ratio'],
            shoulder=data['shoulder'],
            torso=data['torso'],
            occasion=data['occasion'],
            gender=data['gender']
        )
        
        if result is None:
            return jsonify({'error': 'Prediction failed - invalid input values. Please check your selections.'}), 400
        
        # Save recommendation to history (if user is logged in)
        if 'user_id' in session:
            recommendation = Recommendation(
                user_id=session['user_id'],
                height=data['height'],
                body_shape=data['body_shape'],
                leg_ratio=data['leg_ratio'],
                shoulder=data['shoulder'],
                torso=data['torso'],
                occasion=data['occasion'],
                gender=data['gender'],
                recommendation1=result['recommendations'][0],
                recommendation2=result['recommendations'][1],
                recommendation3=result['recommendations'][2],
                confidence1=result['confidences'][0],
                confidence2=result['confidences'][1],
                confidence3=result['confidences'][2],
                avg_confidence=result['avg_confidence']
            )
            db.session.add(recommendation)
            db.session.commit()
        
        return jsonify({
            'recommendations': result['recommendations'],
            'confidences': result['confidences'],
            'avg_confidence': result['avg_confidence'],
            'message': 'Prediction successful'
        }), 200
    
    except Exception as e:
        print(f"Prediction error: {e}")
        return jsonify({'error': f'Prediction error: {str(e)}'}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    """Get user's recommendation history"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'User not logged in'}), 401
        
        user_id = session['user_id']
        recommendations = Recommendation.query.filter_by(
            user_id=user_id
        ).order_by(Recommendation.created_at.desc()).limit(10).all()
        
        history = []
        for rec in recommendations:
            try:
                history.append({
                    'id': rec.id,
                    'height': rec.height,
                    'body_shape': rec.body_shape,
                    'leg_ratio': rec.leg_ratio,
                    'shoulder': rec.shoulder,
                    'torso': rec.torso,
                    'occasion': rec.occasion,
                    'gender': rec.gender,
                    'recommendations': [rec.recommendation1, rec.recommendation2, rec.recommendation3],
                    'confidences': [float(rec.confidence1), float(rec.confidence2), float(rec.confidence3)],
                    'avg_confidence': float(rec.avg_confidence),
                    'created_at': rec.created_at.isoformat() if rec.created_at else None
                })
            except Exception as item_error:
                print(f"Error processing history item {rec.id}: {item_error}")
                continue
        
        return jsonify({'history': history}), 200
    
    except Exception as e:
        print(f"History error: {e}")
        return jsonify({'error': f'Error loading history: {str(e)}'}), 500

@app.route('/api/history/<int:recommendation_id>', methods=['DELETE'])
def delete_recommendation(recommendation_id):
    """Delete a specific recommendation from history"""
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'User not logged in'}), 401
        
        user_id = session['user_id']
        recommendation = Recommendation.query.filter_by(
            id=recommendation_id,
            user_id=user_id
        ).first()
        
        if not recommendation:
            return jsonify({'error': 'Recommendation not found'}), 404
        
        db.session.delete(recommendation)
        db.session.commit()
        
        return jsonify({'message': 'Recommendation deleted successfully'}), 200
    
    except Exception as e:
        print(f"Delete error: {e}")
        return jsonify({'error': f'Error deleting recommendation: {str(e)}'}), 500

@app.route('/api/user', methods=['GET'])
def get_user():
    """Get current user information"""
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            return jsonify({
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'gender': user.gender
            }), 200
    return jsonify({'error': 'User not logged in'}), 401

@app.route('/api/performance', methods=['GET'])
def get_performance_metrics():
    """Get model performance comparison metrics"""
    try:
        import os
        model_dir = os.path.join(os.path.dirname(__file__), '..', 'models', 'saved_models')
        metrics_path = os.path.join(model_dir, 'performance_metrics.json')
        
        if os.path.exists(metrics_path):
            with open(metrics_path, 'r') as f:
                metrics = json.load(f)
            return jsonify({'metrics': metrics}), 200
        else:
            return jsonify({'error': 'Performance metrics not available'}), 404
    
    except Exception as e:
        print(f"Error loading performance metrics: {e}")
        return jsonify({'error': f'Error loading metrics: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """API health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'YourFit AI API is running',
        'ml_models_loaded': ml_model.female_model is not None and ml_model.male_model is not None,
        'models_initialized': models_initialized
    }), 200

# Initialize database and load ML models
def initialize_app():
    """Initialize database and load ML models"""
    global models_initialized
    try:
        # Create database tables
        with app.app_context():
            db.create_all()
        
        # Load ML models
        if ml_model.load_models():
            models_initialized = True
            print("ML models loaded successfully!")
        else:
            print("Warning: Could not load pre-trained models. Will attempt to train them...")
            models_initialized = False
        
        print("YourFit AI initialized successfully!")
    except Exception as e:
        print(f"Error initializing app: {e}")
        models_initialized = False

if __name__ == '__main__':
    # Initialize the app
    initialize_app()
    
    with app.app_context():
        if not ml_model.load_models():
            print("Warning: Could not load pre-trained models. Training new models...")
            # Train models if they don't exist
            current_dir = os.getcwd()
            try:
                os.chdir('../models')
                if ml_model.train_all_models():
                    ml_model.save_models()
                    print("New models trained and saved!")
                os.chdir(current_dir)
            except Exception as e:
                print(f"Error training models: {e}")
                os.chdir(current_dir)
    
    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)