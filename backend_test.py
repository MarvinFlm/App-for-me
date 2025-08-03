import requests
import sys
from datetime import datetime, timedelta
import json

class KawaiiCouplesAPITester:
    def __init__(self, base_url="https://8dec0000-570f-4edc-8c8b-e8ba71c5e363.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_user_email = f"test_{datetime.now().strftime('%H%M%S')}@kawaii.fr"
        self.test_user_name = "Marie Test"
        self.test_password = "test123"

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED {details}")
        else:
            print(f"❌ {name} - FAILED {details}")
        return success

    def test_user_registration(self):
        """Test user registration endpoint"""
        print(f"\n🔍 Testing User Registration...")
        try:
            response = requests.post(f"{self.api_url}/auth/register", json={
                "email": self.test_user_email,
                "name": self.test_user_name,
                "password": self.test_password
            })
            
            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data and 'user' in data:
                    self.token = data['access_token']
                    self.user_id = data['user']['id']
                    return self.log_test("User Registration", True, f"- Token received, User ID: {self.user_id}")
                else:
                    return self.log_test("User Registration", False, f"- Missing token or user data: {data}")
            else:
                return self.log_test("User Registration", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("User Registration", False, f"- Error: {str(e)}")

    def test_duplicate_registration(self):
        """Test duplicate user registration should fail"""
        print(f"\n🔍 Testing Duplicate Registration...")
        try:
            response = requests.post(f"{self.api_url}/auth/register", json={
                "email": self.test_user_email,
                "name": self.test_user_name,
                "password": self.test_password
            })
            
            if response.status_code == 400:
                return self.log_test("Duplicate Registration", True, "- Correctly rejected duplicate email")
            else:
                return self.log_test("Duplicate Registration", False, f"- Expected 400, got {response.status_code}")
                
        except Exception as e:
            return self.log_test("Duplicate Registration", False, f"- Error: {str(e)}")

    def test_user_login(self):
        """Test user login endpoint"""
        print(f"\n🔍 Testing User Login...")
        try:
            response = requests.post(f"{self.api_url}/auth/login", json={
                "email": self.test_user_email,
                "password": self.test_password
            })
            
            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data and 'user' in data:
                    self.token = data['access_token']
                    return self.log_test("User Login", True, f"- Token received")
                else:
                    return self.log_test("User Login", False, f"- Missing token or user data")
            else:
                return self.log_test("User Login", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("User Login", False, f"- Error: {str(e)}")

    def test_invalid_login(self):
        """Test login with invalid credentials"""
        print(f"\n🔍 Testing Invalid Login...")
        try:
            response = requests.post(f"{self.api_url}/auth/login", json={
                "email": self.test_user_email,
                "password": "wrongpassword"
            })
            
            if response.status_code == 401:
                return self.log_test("Invalid Login", True, "- Correctly rejected invalid credentials")
            else:
                return self.log_test("Invalid Login", False, f"- Expected 401, got {response.status_code}")
                
        except Exception as e:
            return self.log_test("Invalid Login", False, f"- Error: {str(e)}")

    def test_get_current_user(self):
        """Test get current user endpoint"""
        print(f"\n🔍 Testing Get Current User...")
        if not self.token:
            return self.log_test("Get Current User", False, "- No token available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            response = requests.get(f"{self.api_url}/auth/me", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('email') == self.test_user_email and data.get('name') == self.test_user_name:
                    return self.log_test("Get Current User", True, f"- User data correct")
                else:
                    return self.log_test("Get Current User", False, f"- User data mismatch: {data}")
            else:
                return self.log_test("Get Current User", False, f"- Status: {response.status_code}")
                
        except Exception as e:
            return self.log_test("Get Current User", False, f"- Error: {str(e)}")

    def test_unauthorized_access(self):
        """Test accessing protected endpoint without token"""
        print(f"\n🔍 Testing Unauthorized Access...")
        try:
            response = requests.get(f"{self.api_url}/auth/me")
            
            if response.status_code == 403:
                return self.log_test("Unauthorized Access", True, "- Correctly rejected request without token")
            else:
                return self.log_test("Unauthorized Access", False, f"- Expected 403, got {response.status_code}")
                
        except Exception as e:
            return self.log_test("Unauthorized Access", False, f"- Error: {str(e)}")

    def test_create_event(self):
        """Test creating an event"""
        print(f"\n🔍 Testing Create Event...")
        if not self.token:
            return self.log_test("Create Event", False, "- No token available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            tomorrow = datetime.now() + timedelta(days=1)
            event_data = {
                "title": "Test Event 🎬",
                "description": "Testing event creation",
                "date": tomorrow.replace(hour=19, minute=30).isoformat()
            }
            
            response = requests.post(f"{self.api_url}/events", json=event_data, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if 'id' in data and data.get('title') == event_data['title']:
                    self.test_event_id = data['id']
                    return self.log_test("Create Event", True, f"- Event created with ID: {self.test_event_id}")
                else:
                    return self.log_test("Create Event", False, f"- Invalid response data: {data}")
            else:
                return self.log_test("Create Event", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Create Event", False, f"- Error: {str(e)}")

    def test_get_events(self):
        """Test retrieving events"""
        print(f"\n🔍 Testing Get Events...")
        if not self.token:
            return self.log_test("Get Events", False, "- No token available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            response = requests.get(f"{self.api_url}/events", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    return self.log_test("Get Events", True, f"- Retrieved {len(data)} events")
                else:
                    return self.log_test("Get Events", True, f"- Retrieved empty events list (valid)")
            else:
                return self.log_test("Get Events", False, f"- Status: {response.status_code}")
                
        except Exception as e:
            return self.log_test("Get Events", False, f"- Error: {str(e)}")

    def test_delete_event(self):
        """Test deleting an event"""
        print(f"\n🔍 Testing Delete Event...")
        if not self.token:
            return self.log_test("Delete Event", False, "- No token available")
        if not hasattr(self, 'test_event_id'):
            return self.log_test("Delete Event", False, "- No event ID available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            response = requests.delete(f"{self.api_url}/events/{self.test_event_id}", headers=headers)
            
            if response.status_code == 200:
                return self.log_test("Delete Event", True, "- Event deleted successfully")
            else:
                return self.log_test("Delete Event", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Delete Event", False, f"- Error: {str(e)}")

    def test_create_event_without_auth(self):
        """Test creating event without authentication"""
        print(f"\n🔍 Testing Create Event Without Auth...")
        try:
            tomorrow = datetime.now() + timedelta(days=1)
            event_data = {
                "title": "Unauthorized Event",
                "description": "This should fail",
                "date": tomorrow.isoformat()
            }
            
            response = requests.post(f"{self.api_url}/events", json=event_data)
            
            if response.status_code == 403:
                return self.log_test("Create Event Without Auth", True, "- Correctly rejected unauthorized request")
            else:
                return self.log_test("Create Event Without Auth", False, f"- Expected 403, got {response.status_code}")
                
        except Exception as e:
            return self.log_test("Create Event Without Auth", False, f"- Error: {str(e)}")

    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Kawaii Couples Backend API Tests")
        print("=" * 50)
        
        # Authentication tests
        self.test_user_registration()
        self.test_duplicate_registration()
        self.test_user_login()
        self.test_invalid_login()
        self.test_get_current_user()
        self.test_unauthorized_access()
        
        # Event management tests
        self.test_create_event()
        self.test_get_events()
        self.test_delete_event()
        self.test_create_event_without_auth()
        
        # Print summary
        print("\n" + "=" * 50)
        print(f"📊 Test Results: {self.tests_passed}/{self.tests_run} tests passed")
        
        if self.tests_passed == self.tests_run:
            print("🎉 All backend tests passed!")
            return 0
        else:
            print(f"⚠️  {self.tests_run - self.tests_passed} tests failed")
            return 1

def main():
    tester = KawaiiCouplesAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())