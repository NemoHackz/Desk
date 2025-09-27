#!/usr/bin/env python3
"""
GameZap Backend API Testing Suite
Tests all backend endpoints for the gaming performance optimization platform
"""

import requests
import json
import sys
from datetime import datetime
import uuid

# Backend URL from frontend/.env
BASE_URL = "https://ping-reducer-1.preview.emergentagent.com/api"

class GameZapAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.test_results = []
        self.created_tip_id = None
        self.created_user_id = str(uuid.uuid4())
        
    def log_test(self, test_name, success, message, response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "response_data": response_data
        })
        
    def test_health_endpoints(self):
        """Test health check and root endpoints"""
        print("\n=== Testing Health Endpoints ===")
        
        # Test root endpoint
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                if "GameZap" in data.get("message", ""):
                    self.log_test("Root Endpoint", True, "Root endpoint working correctly", data)
                else:
                    self.log_test("Root Endpoint", False, f"Unexpected response: {data}")
            else:
                self.log_test("Root Endpoint", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Root Endpoint", False, f"Exception: {str(e)}")
            
        # Test health endpoint
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.log_test("Health Check", True, "Health endpoint working correctly", data)
                else:
                    self.log_test("Health Check", False, f"Unexpected response: {data}")
            else:
                self.log_test("Health Check", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Health Check", False, f"Exception: {str(e)}")
    
    def test_seed_data(self):
        """Test seed data functionality"""
        print("\n=== Testing Seed Data ===")
        
        try:
            response = self.session.post(f"{self.base_url}/seed-data")
            if response.status_code == 200:
                data = response.json()
                if "seeded" in data.get("message", "").lower() or "already" in data.get("message", "").lower():
                    count = data.get("count", 0)
                    self.log_test("Seed Data", True, f"Seed data successful, count: {count}", data)
                else:
                    self.log_test("Seed Data", False, f"Unexpected response: {data}")
            else:
                self.log_test("Seed Data", False, f"Status code: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Seed Data", False, f"Exception: {str(e)}")
    
    def test_optimization_tips_crud(self):
        """Test optimization tips CRUD operations"""
        print("\n=== Testing Optimization Tips CRUD ===")
        
        # Test GET all tips
        try:
            response = self.session.get(f"{self.base_url}/optimization-tips")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list) and len(data) > 0:
                    self.log_test("Get All Tips", True, f"Retrieved {len(data)} optimization tips")
                    # Store first tip ID for later tests
                    if data and len(data) > 0:
                        self.created_tip_id = data[0].get("id")
                else:
                    self.log_test("Get All Tips", False, "No tips returned or invalid format")
            else:
                self.log_test("Get All Tips", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Get All Tips", False, f"Exception: {str(e)}")
        
        # Test GET tips by category
        categories = ["fps", "network", "system", "gpu", "cpu", "memory"]
        for category in categories:
            try:
                response = self.session.get(f"{self.base_url}/optimization-tips/category/{category}")
                if response.status_code == 200:
                    data = response.json()
                    if isinstance(data, list):
                        self.log_test(f"Get Tips by Category ({category})", True, f"Retrieved {len(data)} tips for {category}")
                    else:
                        self.log_test(f"Get Tips by Category ({category})", False, "Invalid response format")
                else:
                    self.log_test(f"Get Tips by Category ({category})", False, f"Status code: {response.status_code}")
            except Exception as e:
                self.log_test(f"Get Tips by Category ({category})", False, f"Exception: {str(e)}")
        
        # Test GET specific tip by ID
        if self.created_tip_id:
            try:
                response = self.session.get(f"{self.base_url}/optimization-tips/{self.created_tip_id}")
                if response.status_code == 200:
                    data = response.json()
                    if data.get("id") == self.created_tip_id:
                        self.log_test("Get Tip by ID", True, f"Retrieved tip with ID: {self.created_tip_id}")
                    else:
                        self.log_test("Get Tip by ID", False, "Tip ID mismatch")
                else:
                    self.log_test("Get Tip by ID", False, f"Status code: {response.status_code}")
            except Exception as e:
                self.log_test("Get Tip by ID", False, f"Exception: {str(e)}")
        
        # Test filtering by difficulty and impact
        try:
            response = self.session.get(f"{self.base_url}/optimization-tips?difficulty=beginner&min_impact=7")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Filter Tips", True, f"Filtered tips returned {len(data)} results")
                else:
                    self.log_test("Filter Tips", False, "Invalid response format")
            else:
                self.log_test("Filter Tips", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Filter Tips", False, f"Exception: {str(e)}")
        
        # Test POST new optimization tip
        new_tip = {
            "title": "Test Gaming Optimization",
            "description": "A test optimization tip for gaming performance",
            "category": "fps",
            "difficulty": "beginner",
            "impact_score": 8,
            "steps": [
                "Step 1: Test step",
                "Step 2: Another test step"
            ],
            "requirements": ["Test requirement"],
            "warnings": ["Test warning"],
            "estimated_improvement": "Test improvement"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/optimization-tips", json=new_tip)
            if response.status_code == 200:
                data = response.json()
                if data.get("title") == new_tip["title"]:
                    self.log_test("Create New Tip", True, f"Created new tip with ID: {data.get('id')}")
                else:
                    self.log_test("Create New Tip", False, "Tip creation failed or data mismatch")
            else:
                self.log_test("Create New Tip", False, f"Status code: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Create New Tip", False, f"Exception: {str(e)}")
    
    def test_user_optimizations(self):
        """Test user optimizations functionality"""
        print("\n=== Testing User Optimizations ===")
        
        if not self.created_tip_id:
            self.log_test("User Optimizations", False, "No tip ID available for testing")
            return
        
        # Test POST user optimization
        user_opt = {
            "tip_id": self.created_tip_id,
            "applied": True,
            "notes": "Test optimization applied successfully"
        }
        
        try:
            response = self.session.post(f"{self.base_url}/user-optimizations?user_id={self.created_user_id}", json=user_opt)
            if response.status_code == 200:
                data = response.json()
                if data.get("tip_id") == self.created_tip_id:
                    self.log_test("Create User Optimization", True, f"Created user optimization for tip: {self.created_tip_id}")
                else:
                    self.log_test("Create User Optimization", False, "User optimization creation failed")
            else:
                self.log_test("Create User Optimization", False, f"Status code: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Create User Optimization", False, f"Exception: {str(e)}")
        
        # Test GET user optimizations
        try:
            response = self.session.get(f"{self.base_url}/user-optimizations/{self.created_user_id}")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get User Optimizations", True, f"Retrieved {len(data)} user optimizations")
                else:
                    self.log_test("Get User Optimizations", False, "Invalid response format")
            else:
                self.log_test("Get User Optimizations", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Get User Optimizations", False, f"Exception: {str(e)}")
    
    def test_system_specs(self):
        """Test system specs functionality"""
        print("\n=== Testing System Specs ===")
        
        # Test POST system specs
        system_specs = {
            "cpu": "Intel Core i7-12700K",
            "gpu": "NVIDIA RTX 4070",
            "ram": "32GB DDR4-3200",
            "storage": "1TB NVMe SSD",
            "os": "Windows 11",
            "monitor_resolution": "2560x1440",
            "target_fps": 144,
            "current_fps": 120,
            "ping": 25
        }
        
        try:
            response = self.session.post(f"{self.base_url}/system-specs", json=system_specs)
            if response.status_code == 200:
                data = response.json()
                if data.get("cpu") == system_specs["cpu"]:
                    created_user_id = data.get("user_id")
                    self.log_test("Create System Specs", True, f"Created system specs for user: {created_user_id}")
                    
                    # Test GET system specs
                    try:
                        response = self.session.get(f"{self.base_url}/system-specs/{created_user_id}")
                        if response.status_code == 200:
                            data = response.json()
                            if data.get("cpu") == system_specs["cpu"]:
                                self.log_test("Get System Specs", True, f"Retrieved system specs for user: {created_user_id}")
                            else:
                                self.log_test("Get System Specs", False, "System specs data mismatch")
                        else:
                            self.log_test("Get System Specs", False, f"Status code: {response.status_code}")
                    except Exception as e:
                        self.log_test("Get System Specs", False, f"Exception: {str(e)}")
                else:
                    self.log_test("Create System Specs", False, "System specs creation failed")
            else:
                self.log_test("Create System Specs", False, f"Status code: {response.status_code}, Response: {response.text}")
        except Exception as e:
            self.log_test("Create System Specs", False, f"Exception: {str(e)}")
    
    def test_analytics(self):
        """Test analytics endpoints"""
        print("\n=== Testing Analytics ===")
        
        # Test category analytics
        try:
            response = self.session.get(f"{self.base_url}/analytics/categories")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Category Analytics", True, f"Retrieved category analytics with {len(data)} categories")
                else:
                    self.log_test("Category Analytics", False, "Invalid response format")
            else:
                self.log_test("Category Analytics", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Category Analytics", False, f"Exception: {str(e)}")
        
        # Test popular tips analytics
        try:
            response = self.session.get(f"{self.base_url}/analytics/popular-tips")
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Popular Tips Analytics", True, f"Retrieved popular tips analytics with {len(data)} entries")
                else:
                    self.log_test("Popular Tips Analytics", False, "Invalid response format")
            else:
                self.log_test("Popular Tips Analytics", False, f"Status code: {response.status_code}")
        except Exception as e:
            self.log_test("Popular Tips Analytics", False, f"Exception: {str(e)}")
    
    def run_all_tests(self):
        """Run all backend tests"""
        print(f"🚀 Starting GameZap Backend API Tests")
        print(f"🔗 Testing against: {self.base_url}")
        print("=" * 60)
        
        # Run all test suites
        self.test_health_endpoints()
        self.test_seed_data()
        self.test_optimization_tips_crud()
        self.test_user_optimizations()
        self.test_system_specs()
        self.test_analytics()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  ❌ {result['test']}: {result['message']}")
        
        return passed_tests, failed_tests, self.test_results

if __name__ == "__main__":
    tester = GameZapAPITester()
    passed, failed, results = tester.run_all_tests()
    
    # Exit with error code if tests failed
    sys.exit(0 if failed == 0 else 1)