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

    # NEW BUDGET FUNCTIONALITY TESTS
    def test_create_expense_transaction(self):
        """Test creating an expense transaction"""
        print(f"\n🔍 Testing Create Expense Transaction...")
        if not self.token:
            return self.log_test("Create Expense Transaction", False, "- No token available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            transaction_data = {
                "title": "Test Restaurant 🍽️",
                "amount": 45.50,
                "category": "restaurant",
                "type": "expense",
                "date": datetime.now().isoformat(),
                "description": "Dîner romantique"
            }
            
            response = requests.post(f"{self.api_url}/transactions", json=transaction_data, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if 'id' in data and data.get('title') == transaction_data['title'] and data.get('amount') == transaction_data['amount']:
                    self.test_expense_id = data['id']
                    return self.log_test("Create Expense Transaction", True, f"- Expense created with ID: {self.test_expense_id}")
                else:
                    return self.log_test("Create Expense Transaction", False, f"- Invalid response data: {data}")
            else:
                return self.log_test("Create Expense Transaction", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Create Expense Transaction", False, f"- Error: {str(e)}")

    def test_create_income_transaction(self):
        """Test creating an income transaction"""
        print(f"\n🔍 Testing Create Income Transaction...")
        if not self.token:
            return self.log_test("Create Income Transaction", False, "- No token available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            transaction_data = {
                "title": "Salary 💰",
                "amount": 2500.00,
                "category": "autre",
                "type": "income",
                "date": datetime.now().isoformat(),
                "description": "Monthly salary"
            }
            
            response = requests.post(f"{self.api_url}/transactions", json=transaction_data, headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if 'id' in data and data.get('title') == transaction_data['title'] and data.get('type') == 'income':
                    self.test_income_id = data['id']
                    return self.log_test("Create Income Transaction", True, f"- Income created with ID: {self.test_income_id}")
                else:
                    return self.log_test("Create Income Transaction", False, f"- Invalid response data: {data}")
            else:
                return self.log_test("Create Income Transaction", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Create Income Transaction", False, f"- Error: {str(e)}")

    def test_get_transactions(self):
        """Test retrieving transactions"""
        print(f"\n🔍 Testing Get Transactions...")
        if not self.token:
            return self.log_test("Get Transactions", False, "- No token available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            response = requests.get(f"{self.api_url}/transactions", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) >= 2:  # Should have at least the 2 transactions we created
                    return self.log_test("Get Transactions", True, f"- Retrieved {len(data)} transactions")
                else:
                    return self.log_test("Get Transactions", False, f"- Expected at least 2 transactions, got {len(data) if isinstance(data, list) else 'invalid data'}")
            else:
                return self.log_test("Get Transactions", False, f"- Status: {response.status_code}")
                
        except Exception as e:
            return self.log_test("Get Transactions", False, f"- Error: {str(e)}")

    def test_get_budget_stats(self):
        """Test retrieving budget statistics"""
        print(f"\n🔍 Testing Get Budget Stats...")
        if not self.token:
            return self.log_test("Get Budget Stats", False, "- No token available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            response = requests.get(f"{self.api_url}/budget/stats", headers=headers)
            
            if response.status_code == 200:
                data = response.json()
                required_fields = ['total_income', 'total_expenses', 'balance', 'expenses_by_category', 'recent_transactions']
                
                if all(field in data for field in required_fields):
                    # Verify calculations
                    expected_balance = data['total_income'] - data['total_expenses']
                    if abs(data['balance'] - expected_balance) < 0.01:  # Allow for floating point precision
                        return self.log_test("Get Budget Stats", True, f"- Stats: Income={data['total_income']}, Expenses={data['total_expenses']}, Balance={data['balance']}")
                    else:
                        return self.log_test("Get Budget Stats", False, f"- Balance calculation error: expected {expected_balance}, got {data['balance']}")
                else:
                    missing_fields = [field for field in required_fields if field not in data]
                    return self.log_test("Get Budget Stats", False, f"- Missing fields: {missing_fields}")
            else:
                return self.log_test("Get Budget Stats", False, f"- Status: {response.status_code}")
                
        except Exception as e:
            return self.log_test("Get Budget Stats", False, f"- Error: {str(e)}")

    def test_delete_transaction(self):
        """Test deleting a transaction"""
        print(f"\n🔍 Testing Delete Transaction...")
        if not self.token:
            return self.log_test("Delete Transaction", False, "- No token available")
        if not hasattr(self, 'test_expense_id'):
            return self.log_test("Delete Transaction", False, "- No transaction ID available")
            
        try:
            headers = {'Authorization': f'Bearer {self.token}'}
            response = requests.delete(f"{self.api_url}/transactions/{self.test_expense_id}", headers=headers)
            
            if response.status_code == 200:
                return self.log_test("Delete Transaction", True, "- Transaction deleted successfully")
            else:
                return self.log_test("Delete Transaction", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Delete Transaction", False, f"- Error: {str(e)}")

    def test_create_transaction_without_auth(self):
        """Test creating transaction without authentication"""
        print(f"\n🔍 Testing Create Transaction Without Auth...")
        try:
            transaction_data = {
                "title": "Unauthorized Transaction",
                "amount": 100.00,
                "category": "autre",
                "type": "expense",
                "date": datetime.now().isoformat()
            }
            
            response = requests.post(f"{self.api_url}/transactions", json=transaction_data)
            
            if response.status_code == 403:
                return self.log_test("Create Transaction Without Auth", True, "- Correctly rejected unauthorized request")
            else:
                return self.log_test("Create Transaction Without Auth", False, f"- Expected 403, got {response.status_code}")
                
        except Exception as e:
            return self.log_test("Create Transaction Without Auth", False, f"- Error: {str(e)}")

    def test_budget_categories(self):
        """Test different budget categories"""
        print(f"\n🔍 Testing Budget Categories...")
        if not self.token:
            return self.log_test("Budget Categories", False, "- No token available")
            
        categories = ['restaurant', 'courses', 'transport', 'divertissement', 'sante', 'logement', 'vetements', 'cadeaux', 'autre']
        headers = {'Authorization': f'Bearer {self.token}'}
        
        try:
            for i, category in enumerate(categories[:3]):  # Test first 3 categories to avoid too many transactions
                transaction_data = {
                    "title": f"Test {category} 💫",
                    "amount": 10.00 + i,
                    "category": category,
                    "type": "expense",
                    "date": datetime.now().isoformat(),
                    "description": f"Testing {category} category"
                }
                
                response = requests.post(f"{self.api_url}/transactions", json=transaction_data, headers=headers)
                
                if response.status_code != 200:
                    return self.log_test("Budget Categories", False, f"- Failed to create transaction for category {category}")
            
            return self.log_test("Budget Categories", True, f"- Successfully created transactions for multiple categories")
                
        except Exception as e:
            return self.log_test("Budget Categories", False, f"- Error: {str(e)}")

    def test_specific_user_registration(self):
        """Test registration with the specific user mentioned in the request"""
        print(f"\n🔍 Testing Specific User Registration (test@budget.fr)...")
        try:
            response = requests.post(f"{self.api_url}/auth/register", json={
                "email": "test@budget.fr",
                "name": "Budget Tester",
                "password": "test123"
            })
            
            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data and 'user' in data:
                    self.budget_token = data['access_token']
                    self.budget_user_id = data['user']['id']
                    return self.log_test("Specific User Registration", True, f"- Budget user registered successfully")
                else:
                    return self.log_test("Specific User Registration", False, f"- Missing token or user data: {data}")
            elif response.status_code == 400:
                # User might already exist, try to login
                login_response = requests.post(f"{self.api_url}/auth/login", json={
                    "email": "test@budget.fr",
                    "password": "test123"
                })
                if login_response.status_code == 200:
                    data = login_response.json()
                    self.budget_token = data['access_token']
                    self.budget_user_id = data['user']['id']
                    return self.log_test("Specific User Registration", True, f"- Budget user already exists, logged in successfully")
                else:
                    return self.log_test("Specific User Registration", False, f"- User exists but login failed: {login_response.status_code}")
            else:
                return self.log_test("Specific User Registration", False, f"- Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            return self.log_test("Specific User Registration", False, f"- Error: {str(e)}")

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
        
        # NEW BUDGET FUNCTIONALITY TESTS
        print("\n" + "=" * 30)
        print("🏦 BUDGET FUNCTIONALITY TESTS")
        print("=" * 30)
        
        # Test specific user from request
        self.test_specific_user_registration()
        
        # Budget transaction tests
        self.test_create_expense_transaction()
        self.test_create_income_transaction()
        self.test_get_transactions()
        self.test_get_budget_stats()
        self.test_delete_transaction()
        self.test_create_transaction_without_auth()
        self.test_budget_categories()
        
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