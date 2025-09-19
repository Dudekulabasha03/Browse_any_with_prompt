#!/usr/bin/env python3
"""Setup script for Browse Any With Prompt."""

import subprocess
import sys
import os
from pathlib import Path


def run_command(cmd, description):
    """Run a command and handle errors."""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False


def setup_environment():
    """Setup the development environment."""
    print("🚀 Setting up Browse Any With Prompt")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 11):
        print("❌ Python 3.11 or higher is required")
        return False
    
    print(f"✅ Python version: {sys.version_info.major}.{sys.version_info.minor}")
    
    # Create virtual environment if it doesn't exist
    if not Path(".venv").exists():
        if not run_command("python3 -m venv .venv", "Creating virtual environment"):
            return False
    else:
        print("✅ Virtual environment already exists")
    
    # Activate virtual environment and install dependencies
    if sys.platform == "win32":
        pip_cmd = ".venv\\Scripts\\pip"
        python_cmd = ".venv\\Scripts\\python"
    else:
        pip_cmd = ".venv/bin/pip"
        python_cmd = ".venv/bin/python"
    
    # Upgrade pip
    if not run_command(f"{pip_cmd} install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies"):
        return False
    
    # Install playwright browsers
    if not run_command(f"{python_cmd} -m playwright install chromium --with-deps", "Installing Playwright browsers"):
        return False
    
    # Copy environment file if it doesn't exist
    if not Path(".env").exists():
        if Path(".env.example").exists():
            if sys.platform == "win32":
                run_command("copy .env.example .env", "Creating .env file")
            else:
                run_command("cp .env.example .env", "Creating .env file")
        else:
            print("⚠️ .env.example not found, please create .env manually")
    else:
        print("✅ .env file already exists")
    
    # Create screenshots directory
    os.makedirs("screenshots", exist_ok=True)
    print("✅ Screenshots directory created")
    
    print("\\n🎉 Setup completed successfully!")
    print("\\n📝 Next steps:")
    print("1. Edit .env file and add your GROQ_API_KEY")
    print("2. Run quick test: python examples/quick_test.py")
    print("3. Run full tests: pytest tests/")
    print("4. Start web UI: python main.py --mode webui")
    print("5. Start CLI: python main.py --mode cli")
    
    return True


def run_tests():
    """Run the test suite."""
    print("🧪 Running test suite...")
    
    # Check if virtual environment is activated
    if sys.platform == "win32":
        python_cmd = ".venv\\Scripts\\python"
    else:
        python_cmd = ".venv/bin/python"
    
    if not run_command(f"{python_cmd} -m pytest tests/ -v", "Running tests"):
        return False
    
    print("✅ All tests passed!")
    return True


def main():
    """Main setup function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Setup Browse Any With Prompt")
    parser.add_argument("--test", action="store_true", help="Run tests after setup")
    parser.add_argument("--quick-test", action="store_true", help="Run quick functionality test")
    
    args = parser.parse_args()
    
    # Run setup
    if not setup_environment():
        sys.exit(1)
    
    # Run tests if requested
    if args.test:
        print("\\n" + "=" * 50)
        if not run_tests():
            sys.exit(1)
    
    # Run quick test if requested
    if args.quick_test:
        print("\\n" + "=" * 50)
        if sys.platform == "win32":
            python_cmd = ".venv\\Scripts\\python"
        else:
            python_cmd = ".venv/bin/python"
        run_command(f"{python_cmd} examples/quick_test.py", "Running quick test")


if __name__ == "__main__":
    main()
