#!/usr/bin/env python3
"""
Test script to check if all imports work correctly
"""

def test_imports():
    """Test all required imports"""
    try:
        print("Testing imports...")
        
        # Test FastAPI
        import fastapi
        print("✅ FastAPI imported successfully")
        
        # Test uvicorn
        import uvicorn
        print("✅ Uvicorn imported successfully")
        
        # Test Motor
        import motor
        print("✅ Motor imported successfully")
        
        # Test Pydantic
        import pydantic
        print("✅ Pydantic imported successfully")
        
        # Test PyMongo
        import pymongo
        print("✅ PyMongo imported successfully")
        
        # Test python-dotenv
        import dotenv
        print("✅ Python-dotenv imported successfully")
        
        print("\n🎉 All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please install missing dependencies with: pip install -r requirements.txt")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == "__main__":
    test_imports()
