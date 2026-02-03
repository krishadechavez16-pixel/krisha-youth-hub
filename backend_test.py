import requests
import sys
import json
from datetime import datetime

class YouthHubAPITester:
    def __init__(self, base_url="https://activity-tracker-pro.preview.emergentagent.com"):
        self.base_url = base_url
        self.session_token = "test_session_1770132367929"
        self.user_id = "test-user-1770132367929"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_ids = {
            'programs': [],
            'activities': [],
            'attendance': [],
            'resources': []
        }

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Authorization': f'Bearer {self.session_token}'}
        if files is None:
            headers['Content-Type'] = 'application/json'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                if files:
                    # Don't set Content-Type for file uploads, let requests handle it
                    auth_headers = {'Authorization': f'Bearer {self.session_token}'}
                    response = requests.post(url, headers=auth_headers, files=files, data=data)
                else:
                    response = requests.post(url, headers=headers, json=data)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                if response.content:
                    try:
                        response_data = response.json()
                        print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                        return True, response_data
                    except:
                        print(f"   Response: {response.text[:200]}...")
                        return True, {}
                return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:500]}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_auth_endpoints(self):
        print("\n" + "="*50)
        print("TESTING AUTHENTICATION ENDPOINTS")
        print("="*50)
        
        # Test /auth/me
        success, user_data = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        
        if success and user_data:
            print(f"✅ User authenticated: {user_data.get('name', 'Unknown')}")
            print(f"   User ID: {user_data.get('user_id', 'Unknown')}")
            print(f"   Email: {user_data.get('email', 'Unknown')}")
        
        return success

    def test_dashboard_stats(self):
        print("\n" + "="*50)
        print("TESTING DASHBOARD STATS")
        print("="*50)
        
        success, stats = self.run_test(
            "Get Dashboard Stats",
            "GET",
            "dashboard/stats",
            200
        )
        
        if success and stats:
            print(f"✅ Stats retrieved:")
            print(f"   Programs: {stats.get('programs_count', 0)}")
            print(f"   Activities: {stats.get('activities_count', 0)}")
            print(f"   Attendance: {stats.get('attendance_count', 0)}")
            print(f"   Resources: {stats.get('resources_count', 0)}")
        
        return success

    def test_programs_crud(self):
        print("\n" + "="*50)
        print("TESTING PROGRAMS CRUD")
        print("="*50)
        
        # Test GET programs (empty initially)
        success, programs = self.run_test(
            "Get Programs (Initially Empty)",
            "GET",
            "programs",
            200
        )
        
        if not success:
            return False
            
        # Test CREATE program
        program_data = {
            "title": "Youth Soccer Program",
            "description": "Weekly soccer training for ages 12-18",
            "category": "sports",
            "color": "#7C3AED"
        }
        
        success, created_program = self.run_test(
            "Create Program",
            "POST",
            "programs",
            200,
            data=program_data
        )
        
        if success and created_program:
            program_id = created_program.get('program_id')
            self.created_ids['programs'].append(program_id)
            print(f"✅ Created program with ID: {program_id}")
        else:
            return False
            
        # Test GET programs (should have 1 now)
        success, programs = self.run_test(
            "Get Programs (After Creation)",
            "GET",
            "programs",
            200
        )
        
        if success and len(programs) >= 1:
            print(f"✅ Found {len(programs)} program(s)")
        
        return success

    def test_activities_crud(self):
        print("\n" + "="*50)
        print("TESTING ACTIVITIES CRUD")
        print("="*50)
        
        if not self.created_ids['programs']:
            print("❌ No programs available for activity testing")
            return False
            
        program_id = self.created_ids['programs'][0]
        
        # Test CREATE activity
        activity_data = {
            "program_id": program_id,
            "title": "Soccer Practice Session",
            "date": "2025-01-15",
            "start_time": "16:00",
            "end_time": "17:30",
            "location": "Community Sports Center"
        }
        
        success, created_activity = self.run_test(
            "Create Activity",
            "POST",
            "activities",
            200,
            data=activity_data
        )
        
        if success and created_activity:
            activity_id = created_activity.get('activity_id')
            self.created_ids['activities'].append(activity_id)
            print(f"✅ Created activity with ID: {activity_id}")
        else:
            return False
            
        # Test GET activities
        success, activities = self.run_test(
            "Get All Activities",
            "GET",
            "activities",
            200
        )
        
        if success and len(activities) >= 1:
            print(f"✅ Found {len(activities)} activity/activities")
            
        # Test GET activities by program
        success, program_activities = self.run_test(
            "Get Activities by Program",
            "GET",
            f"activities?program_id={program_id}",
            200
        )
        
        if success:
            print(f"✅ Found {len(program_activities)} activities for program")
        
        return success

    def test_attendance_crud(self):
        print("\n" + "="*50)
        print("TESTING ATTENDANCE CRUD")
        print("="*50)
        
        if not self.created_ids['activities']:
            print("❌ No activities available for attendance testing")
            return False
            
        activity_id = self.created_ids['activities'][0]
        
        # Test CREATE attendance (check-in)
        attendance_data = {
            "activity_id": activity_id,
            "participant_name": "John Doe",
            "participant_email": "john.doe@example.com"
        }
        
        success, created_attendance = self.run_test(
            "Create Attendance (Check-in)",
            "POST",
            "attendance",
            200,
            data=attendance_data
        )
        
        if success and created_attendance:
            attendance_id = created_attendance.get('attendance_id')
            self.created_ids['attendance'].append(attendance_id)
            print(f"✅ Created attendance with ID: {attendance_id}")
        else:
            return False
            
        # Test GET attendance
        success, attendance_records = self.run_test(
            "Get All Attendance",
            "GET",
            "attendance",
            200
        )
        
        if success and len(attendance_records) >= 1:
            print(f"✅ Found {len(attendance_records)} attendance record(s)")
            
        # Test checkout
        checkout_data = {
            "attendance_id": self.created_ids['attendance'][0]
        }
        
        success, checkout_response = self.run_test(
            "Checkout Attendance",
            "POST",
            "attendance/checkout",
            200,
            data=checkout_data
        )
        
        return success

    def test_resources_crud(self):
        print("\n" + "="*50)
        print("TESTING RESOURCES CRUD")
        print("="*50)
        
        # Test GET resources (empty initially)
        success, resources = self.run_test(
            "Get Resources (Initially Empty)",
            "GET",
            "resources",
            200
        )
        
        if not success:
            return False
            
        # Test CREATE resource (file upload simulation)
        # For testing, we'll create a simple text file
        test_file_content = b"This is a test resource file for youth programs."
        files = {
            'file': ('test_resource.txt', test_file_content, 'text/plain')
        }
        data = {
            'title': 'Youth Program Guidelines',
            'description': 'Guidelines for running effective youth programs'
        }
        
        success, created_resource = self.run_test(
            "Upload Resource",
            "POST",
            "resources",
            200,
            data=data,
            files=files
        )
        
        if success and created_resource:
            resource_id = created_resource.get('resource_id')
            self.created_ids['resources'].append(resource_id)
            print(f"✅ Created resource with ID: {resource_id}")
        else:
            return False
            
        # Test GET resources (should have 1 now)
        success, resources = self.run_test(
            "Get Resources (After Upload)",
            "GET",
            "resources",
            200
        )
        
        if success and len(resources) >= 1:
            print(f"✅ Found {len(resources)} resource(s)")
        
        return success

    def test_reports_pdf(self):
        print("\n" + "="*50)
        print("TESTING PDF REPORT GENERATION")
        print("="*50)
        
        # Test PDF generation for all activities
        success, pdf_response = self.run_test(
            "Generate Attendance PDF (All Activities)",
            "GET",
            "reports/attendance-pdf",
            200
        )
        
        if success:
            print("✅ PDF report generated successfully")
            
        # Test PDF for specific activity if available
        if self.created_ids['activities']:
            activity_id = self.created_ids['activities'][0]
            success, activity_pdf = self.run_test(
                "Generate Attendance PDF (Specific Activity)",
                "GET",
                f"reports/attendance-pdf?activity_id={activity_id}",
                200
            )
            
            if success:
                print("✅ Activity-specific PDF report generated")
        
        return success

    def test_cleanup(self):
        print("\n" + "="*50)
        print("TESTING CLEANUP (DELETE OPERATIONS)")
        print("="*50)
        
        # Delete resources
        for resource_id in self.created_ids['resources']:
            success, _ = self.run_test(
                f"Delete Resource {resource_id}",
                "DELETE",
                f"resources/{resource_id}",
                200
            )
            
        # Delete activities
        for activity_id in self.created_ids['activities']:
            success, _ = self.run_test(
                f"Delete Activity {activity_id}",
                "DELETE",
                f"activities/{activity_id}",
                200
            )
            
        # Delete programs
        for program_id in self.created_ids['programs']:
            success, _ = self.run_test(
                f"Delete Program {program_id}",
                "DELETE",
                f"programs/{program_id}",
                200
            )
            
        return True

    def run_all_tests(self):
        """Run all backend API tests"""
        print("🚀 Starting Youth Hub Tracker Backend API Tests")
        print(f"Backend URL: {self.base_url}")
        print(f"Session Token: {self.session_token[:20]}...")
        
        # Test authentication first
        if not self.test_auth_endpoints():
            print("\n❌ Authentication failed, stopping all tests")
            return 1
            
        # Test dashboard stats
        self.test_dashboard_stats()
        
        # Test CRUD operations
        self.test_programs_crud()
        self.test_activities_crud()  
        self.test_attendance_crud()
        self.test_resources_crud()
        
        # Test reports
        self.test_reports_pdf()
        
        # Cleanup
        self.test_cleanup()
        
        # Print final results
        print("\n" + "="*50)
        print("FINAL TEST RESULTS")
        print("="*50)
        print(f"📊 Tests passed: {self.tests_passed}/{self.tests_run}")
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"📈 Success rate: {success_rate:.1f}%")
        
        if success_rate >= 80:
            print("🎉 Backend testing completed successfully!")
            return 0
        else:
            print("⚠️ Backend has significant issues that need attention")
            return 1

def main():
    tester = YouthHubAPITester()
    return tester.run_all_tests()

if __name__ == "__main__":
    sys.exit(main())