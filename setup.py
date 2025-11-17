#!/usr/bin/env python3
"""
Environment setup script for Global News Topic Tracker
"""

import os
import sys
import subprocess
from pathlib import Path

def create_env_file():
    """Create .env file from template."""
    env_file = Path('.env')
    env_example = Path('env_example.txt')
    
    if not env_file.exists() and env_example.exists():
        # Copy example to .env
        with open(env_example, 'r') as f:
            content = f.read()
        
        with open(env_file, 'w') as f:
            f.write(content)
        
        print("✅ Created .env file from template")
        print("⚠️  Please edit .env file and add your actual Groq API key")
    elif env_file.exists():
        print("✅ .env file already exists")
    else:
        print("❌ Could not find env_example.txt")

def install_dependencies():
    """Install required Python packages."""
    try:
        # Try to install with --user flag first
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--user', '-r', 'requirements.txt'])
        print("✅ Dependencies installed successfully (user installation)")
        return True
    except subprocess.CalledProcessError:
        try:
            # Try with --break-system-packages as fallback
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--break-system-packages', '-r', 'requirements.txt'])
            print("✅ Dependencies installed successfully (system installation)")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            print("💡 Try creating a virtual environment:")
            print("   python3 -m venv venv")
            print("   source venv/bin/activate")
            print("   pip install -r requirements.txt")
            return False

def create_directories():
    """Create necessary directories."""
    directories = ['outputs', 'logs']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    else:
        print(f"✅ Python version {sys.version.split()[0]} is compatible")
        return True

def main():
    """Main setup function."""
    print("🔧 Setting up Global News Topic Tracker...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Create .env file
    create_env_file()
    
    # Install dependencies
    if install_dependencies():
        print("\n🎉 Setup completed successfully!")
        print("\nNext steps:")
        print("1. Edit .env file and add your Groq API key")
        print("2. Run: python main.py setup")
        print("3. Run: python main.py track")
    else:
        print("\n❌ Setup failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == '__main__':
    main()
