#!/usr/bin/env python3
"""
YourFit AI - Deployment Script
Simple script to run the application with proper configuration
"""

import os
import sys
import subprocess
import time

def check_dependencies():
    """Check if all required packages are installed"""
    print("🔍 Checking dependencies...")
    
    required_packages = [
        'flask', 'scikit-learn', 'pandas', 'numpy',
        'joblib', 'flask-cors', 'flask-sqlalchemy',
        'werkzeug', 'python-dotenv', 'bcrypt'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {missing_packages}")
        print("💡 Run: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies satisfied!")
    return True

def train_models():
    """Train ML models if they don't exist"""
    models_dir = "models/saved_models"
    
    if not os.path.exists(models_dir) or not os.listdir(models_dir):
        print("🤖 Training ML models...")
        
        current_dir = os.getcwd()
        os.chdir("models")
        
        try:
            result = subprocess.run([sys.executable, "train_model.py"], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Models trained successfully!")
            else:
                print(f"❌ Model training failed: {result.stderr}")
                return False
        except Exception as e:
            print(f"❌ Error training models: {e}")
            return False
        finally:
            os.chdir(current_dir)
    else:
        print("✅ ML models already exist!")
    
    return True

def run_application(port=5001):
    """Run the Flask application"""
    print(f"🚀 Starting YourFit AI on port {port}...")
    
    # Set environment variables
    os.environ['FLASK_ENV'] = 'development'
    os.environ['FLASK_DEBUG'] = '1'
    
    # Change to backend directory
    current_dir = os.getcwd()
    os.chdir("backend")
    
    try:
        # Update the app.py to use the specified port
        with open("app.py", "r") as f:
            content = f.read()
        
        # Replace the port in the run command
        updated_content = content.replace(
            "app.run(host='0.0.0.0', port=5000, debug=True)",
            f"app.run(host='0.0.0.0', port={port}, debug=True)"
        )
        
        with open("app.py", "w") as f:
            f.write(updated_content)
        
        # Run the application
        print(f"🌐 Application will be available at:")
        print(f"   http://localhost:{port}")
        print(f"   http://127.0.0.1:{port}")
        print()
        print("📚 Features available:")
        print("   • Home page with AI recommendation form")
        print("   • User registration and login")
        print("   • Personal dashboard with history")
        print("   • Pakistani fashion recommendations for men & women")
        print()
        print("🔧 API endpoints:")
        print(f"   • Health: http://localhost:{port}/api/health")
        print(f"   • Predict: http://localhost:{port}/api/predict")
        print(f"   • History: http://localhost:{port}/api/history")
        print()
        print("⏹️  Press Ctrl+C to stop the application")
        print("=" * 60)
        
        # Run Flask app
        subprocess.run([sys.executable, "app.py"])
        
    except KeyboardInterrupt:
        print("\n👋 YourFit AI stopped. Thank you for using our application!")
    except Exception as e:
        print(f"❌ Error running application: {e}")
    finally:
        os.chdir(current_dir)

def main():
    """Main function"""
    print("🌟 YourFit AI - Pakistani Fashion AI Stylist")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        return
    
    # Train models if needed
    if not train_models():
        return
    
    # Run application
    port = 5001  # Use port 5001 to avoid conflicts
    run_application(port)

if __name__ == "__main__":
    main()