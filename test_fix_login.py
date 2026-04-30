# test_fix_login.py
import requests
import json

BASE_URL = "http://localhost:8000"

def test_with_correct_format():
    """Test login with correct form-urlencoded format"""
    print("=== Testing with CORRECT format (form-urlencoded) ===")
    
    # First, make sure user exists
    print("1. Creating test user if not exists...")
    register_data = {
        "email": "testlogin@example.com",
        "username": "testlogin",
        "full_name": "Test Login User",
        "password": "testpass123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/register", json=register_data)
        if response.status_code == 200:
            print(f"✓ User created: {response.json()['username']}")
        elif response.status_code == 400:
            print("⚠ User already exists")
        else:
            print(f"✗ Registration failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Registration error: {e}")
    
    # Test login with CORRECT format
    print("\n2. Testing login with form-urlencoded...")
    login_data = "username=testlogin&password=testpass123"
    
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/token",
            data=login_data,  # Important: data= not json=
            headers=headers
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 200:
            print("✓ LOGIN SUCCESSFUL!")
            token_data = response.json()
            print(f"Token: {token_data['access_token'][:50]}...")
            return token_data['access_token']
        elif response.status_code == 422:
            print("✗ 422 Unprocessable Entity - Request format error")
            print("Possible causes:")
            print("1. Wrong Content-Type header")
            print("2. Missing required fields")
            print("3. Malformed request body")
            
    except Exception as e:
        print(f"✗ Request error: {e}")
        
    return None

def test_with_wrong_format():
    """Test login with wrong JSON format (what might be happening)"""
    print("\n=== Testing with WRONG format (JSON) ===")
    
    login_data = {
        "username": "testlogin",
        "password": "testpass123"
    }
    
    headers = {
        "Content-Type": "application/json"  # Wrong for this endpoint!
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/token",
            json=login_data,  # Wrong: using json= instead of data=
            headers=headers
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
    except Exception as e:
        print(f"✗ Error: {e}")

def test_different_methods():
    """Test different ways to send the request"""
    print("\n=== Testing Different Request Methods ===")
    
    # Method 1: Using data= with dict
    print("\nMethod 1: data= with dict")
    response = requests.post(
        f"{BASE_URL}/token",
        data={"username": "testlogin", "password": "testpass123"}
    )
    print(f"Status: {response.status_code}")
    
    # Method 2: Using data= with string
    print("\nMethod 2: data= with string")
    response = requests.post(
        f"{BASE_URL}/token",
        data="username=testlogin&password=testpass123"
    )
    print(f"Status: {response.status_code}")
    
    # Method 3: Using params= (wrong, but let's test)
    print("\nMethod 3: params= (query parameters - WRONG)")
    response = requests.post(
        f"{BASE_URL}/token",
        params={"username": "testlogin", "password": "testpass123"}
    )
    print(f"Status: {response.status_code}")

def check_swagger_format():
    """Check what Swagger UI is sending"""
    print("\n=== What Swagger UI Sends ===")
    print("Swagger UI should send:")
    print("Content-Type: application/x-www-form-urlencoded")
    print("Body: username=testlogin&password=testpass123&grant_type=password")
    print("\nNote: OAuth2PasswordRequestForm expects 'username' and 'password' fields")
    print("The 'grant_type' field is optional and can be empty")

if __name__ == "__main__":
    print("=== LOGIN ENDPOINT TROUBLESHOOTING ===")
    
    # Run tests
    token = test_with_correct_format()
    test_with_wrong_format()
    test_different_methods()
    check_swagger_format()
    
    if token:
        print("\n=== TESTING WITH TOKEN ===")
        headers = {"Authorization": f"Bearer {token}"}
        try:
            response = requests.get(f"{BASE_URL}/me", headers=headers)
            print(f"GET /me Status: {response.status_code}")
            print(f"User Info: {response.json()}")
        except Exception as e:
            print(f"✗ Error testing /me: {e}")