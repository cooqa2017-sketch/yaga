#!/usr/bin/env python3
"""Smoke tests script for macOS M1 translator application

Run comprehensive tests to verify functionality on macOS M1.
This script performs system checks and runs the test suite.

Usage:
    python scripts/smoke_tests.py
    python scripts/smoke_tests.py --verbose
"""

import sys
import os
import platform
import struct
import subprocess
from pathlib import Path


def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 67)
    print(f"  {title}")
    print("=" * 67)


def print_section(title):
    """Print a formatted section title"""
    print(f"\n{title}")
    print("-" * 67)


def check_python_version():
    """Check Python version and architecture"""
    print_section("1. Checking Python Installation")
    
    print(f"   Python version: {sys.version.split()[0]}")
    print(f"   Python executable: {sys.executable}")
    
    processor = platform.processor()
    is_64bit = struct.calcsize('P') == 8
    
    print(f"   Architecture: {processor}")
    print(f"   64-bit: {is_64bit}")
    
    if not is_64bit:
        print("   ✗ WARNING: Running 32-bit Python - performance may be affected")
        return False
    
    if processor == "arm64" or "arm" in processor.lower():
        print("   ✓ Running native ARM64 Python (optimal for M1)")
    elif processor == "i386" or "x86" in processor.lower():
        print("   ⚠️  Running Intel/x86 Python (Rosetta emulation)")
    
    return True


def check_virtual_env():
    """Check if virtual environment is activated"""
    print_section("2. Checking Virtual Environment")
    
    venv = os.environ.get("VIRTUAL_ENV")
    if not venv:
        print("   ✗ No virtual environment activated")
        print("   Run: source venv/bin/activate")
        return False
    
    print(f"   ✓ Virtual environment: {venv}")
    return True


def check_dependencies():
    """Check required dependencies"""
    print_section("3. Checking Dependencies")
    
    dependencies = {
        "PyQt5": "PyQt5",
        "openai": "OpenAI SDK",
        "dotenv": "python-dotenv",
        "pytest": "pytest",
    }
    
    all_ok = True
    for module, name in dependencies.items():
        try:
            __import__(module)
            print(f"   ✓ {name} installed")
        except ImportError:
            print(f"   ✗ {name} NOT installed")
            all_ok = False
    
    return all_ok


def check_api_key():
    """Check API key configuration"""
    print_section("4. Checking API Key Configuration")
    
    env_file = Path(".env")
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()
        
        if "OPENAI_API_KEY" in content:
            print("   ✓ .env file exists with OPENAI_API_KEY")
            return True
        else:
            print("   ✗ .env file exists but missing OPENAI_API_KEY")
            return False
    else:
        print("   ⚠️  No .env file found")
        print("   Run: cp .env.template .env")
        print("   Then edit with your API key")
        return False


def run_pytest(test_class=None):
    """Run pytest with optional test class filter"""
    if test_class:
        test_path = f"tests/test_smoke_macos_m1.py::{test_class}"
    else:
        test_path = "tests/test_smoke_macos_m1.py"
    
    cmd = [sys.executable, "-m", "pytest", test_path, "-v", "--tb=short"]
    return subprocess.run(cmd).returncode == 0


def run_tests():
    """Run all smoke tests"""
    print_section("5. Running History Manager Tests")
    if not run_pytest("TestHistoryManager"):
        return False
    
    print_section("6. Running Translator Service Tests")
    if not run_pytest("TestTranslatorService"):
        return False
    
    print_section("7. Running macOS M1 Compatibility Tests")
    if not run_pytest("TestM1Compatibility"):
        return False
    
    print_section("8. Running File Operations Tests")
    if not run_pytest("TestFileOperations"):
        return False
    
    print_section("9. Running Save & History Integration Tests")
    if not run_pytest("TestSaveAndHistory"):
        return False
    
    print_section("10. Running All Smoke Tests")
    if not run_pytest():
        return False
    
    return True


def print_next_steps():
    """Print next steps for GUI testing"""
    print("\nGUI Application Test:")
    print("=" * 67)
    print("   Run: python main.py")
    print("\n   Then:")
    print("   1. Enter source text in the input field")
    print("   2. Select target language")
    print("   3. Click 'Translate' button")
    print("   4. Click 'Save Output' to save with metadata")
    print("   5. Click 'History' to view translation history")
    print("\n   Check saved files at: ~/.translator/history.json")
    print("")


def main():
    """Main entry point"""
    print_header("macOS M1 Translator - Smoke Tests")
    
    # Run system checks
    checks = [
        ("Python", check_python_version),
        ("Virtual Environment", check_virtual_env),
        ("Dependencies", check_dependencies),
        ("API Key", check_api_key),
    ]
    
    all_checks_ok = True
    for check_name, check_func in checks:
        try:
            if not check_func():
                all_checks_ok = False
        except Exception as e:
            print(f"   ✗ Error during {check_name} check: {str(e)}")
            all_checks_ok = False
    
    if not all_checks_ok:
        print("\n⚠️  Some checks failed. Please fix issues above before running tests.")
        return 1
    
    # Run tests
    try:
        if not run_tests():
            print("\n✗ Some tests failed!")
            return 1
    except Exception as e:
        print(f"\n✗ Error running tests: {str(e)}")
        return 1
    
    print_header("✓ Smoke tests completed successfully!")
    print_next_steps()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
