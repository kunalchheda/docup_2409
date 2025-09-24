#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Document Summarizer
Tests all endpoints and workflows end-to-end
"""

import requests
import json
import os
import tempfile
from pathlib import Path
import time
from datetime import datetime

# Configuration
BASE_URL = "https://docdigest.preview.emergentagent.com/api"
TEST_SID = "TEST_USER_001"
TEST_ECI = "1234567890"
TEST_CLIENT_NAME = "Test Corporation"
TEST_INDUSTRY = "Banking and Financial Services"

class DocumentSummarizerTester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name, success, details="", response_data=None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "timestamp": datetime.now().isoformat(),
            "response_data": response_data
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        if response_data and not success:
            print(f"   Response: {response_data}")
    
    def test_health_check(self):
        """Test health check endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            self.log_test(
                "Health Check", 
                success, 
                f"Status: {response.status_code}",
                data
            )
            return success
        except Exception as e:
            self.log_test("Health Check", False, f"Exception: {str(e)}")
            return False
    
    def test_get_industries(self):
        """Test industries endpoint"""
        try:
            response = self.session.get(f"{self.base_url}/industries")
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                industries = data.get("industries", [])
                has_test_industry = TEST_INDUSTRY in industries
                details = f"Found {len(industries)} industries, test industry present: {has_test_industry}"
                success = success and has_test_industry
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("Get Industries", success, details, data)
            return success
        except Exception as e:
            self.log_test("Get Industries", False, f"Exception: {str(e)}")
            return False
    
    def test_sid_initialization(self):
        """Test SID initialization"""
        try:
            payload = {"sid": TEST_SID}
            response = self.session.post(f"{self.base_url}/sid/init", json=payload)
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                expected_fields = ["sid", "existing_ecis", "status"]
                has_fields = all(field in data for field in expected_fields)
                details = f"SID: {data.get('sid')}, Status: {data.get('status')}, Fields present: {has_fields}"
                success = success and has_fields and data.get("sid") == TEST_SID
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("SID Initialization", success, details, data)
            return success
        except Exception as e:
            self.log_test("SID Initialization", False, f"Exception: {str(e)}")
            return False
    
    def test_eci_creation(self):
        """Test ECI creation"""
        try:
            payload = {
                "eci": TEST_ECI,
                "client_name": TEST_CLIENT_NAME,
                "industry": TEST_INDUSTRY
            }
            response = self.session.post(f"{self.base_url}/sid/{TEST_SID}/eci", json=payload)
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                expected_fields = ["eci", "client_name", "industry", "status"]
                has_fields = all(field in data for field in expected_fields)
                correct_data = (
                    data.get("eci") == TEST_ECI and
                    data.get("client_name") == TEST_CLIENT_NAME and
                    data.get("industry") == TEST_INDUSTRY
                )
                details = f"ECI: {data.get('eci')}, Status: {data.get('status')}, Data correct: {correct_data}"
                success = success and has_fields and correct_data
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("ECI Creation", success, details, data)
            return success
        except Exception as e:
            self.log_test("ECI Creation", False, f"Exception: {str(e)}")
            return False
    
    def test_eci_validation(self):
        """Test ECI validation with invalid data"""
        try:
            # Test invalid ECI (not 10 digits)
            payload = {
                "eci": "123",
                "client_name": TEST_CLIENT_NAME,
                "industry": TEST_INDUSTRY
            }
            response = self.session.post(f"{self.base_url}/sid/{TEST_SID}/eci", json=payload)
            invalid_eci_rejected = response.status_code == 422
            
            # Test invalid industry
            payload = {
                "eci": "9876543210",
                "client_name": TEST_CLIENT_NAME,
                "industry": "Invalid Industry"
            }
            response = self.session.post(f"{self.base_url}/sid/{TEST_SID}/eci", json=payload)
            invalid_industry_rejected = response.status_code == 422
            
            success = invalid_eci_rejected and invalid_industry_rejected
            details = f"Invalid ECI rejected: {invalid_eci_rejected}, Invalid industry rejected: {invalid_industry_rejected}"
            
            self.log_test("ECI Validation", success, details)
            return success
        except Exception as e:
            self.log_test("ECI Validation", False, f"Exception: {str(e)}")
            return False
    
    def test_get_ecis(self):
        """Test getting ECIs for a SID"""
        try:
            response = self.session.get(f"{self.base_url}/sid/{TEST_SID}/ecis")
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                ecis = data.get("ecis", [])
                has_test_eci = any(eci.get("eci") == TEST_ECI for eci in ecis)
                details = f"Found {len(ecis)} ECIs, test ECI present: {has_test_eci}"
                success = success and has_test_eci
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("Get ECIs", success, details, data)
            return success
        except Exception as e:
            self.log_test("Get ECIs", False, f"Exception: {str(e)}")
            return False
    
    def create_test_files(self):
        """Create test files for upload"""
        test_files = {}
        
        # Create a text file
        txt_content = """This is a test document for the Document Summarizer application.
        
Company: Test Corporation
Industry: Banking and Financial Services
Revenue: $100M annually
Employees: 500+
Market Position: Leading regional bank

Financial Highlights:
- Strong revenue growth of 15% YoY
- Improved profit margins
- Solid balance sheet
- Expanding customer base"""
        
        txt_file = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False)
        txt_file.write(txt_content)
        txt_file.close()
        test_files['txt'] = txt_file.name
        
        # Create a CSV file
        csv_content = """Metric,Q1,Q2,Q3,Q4
Revenue,25000000,27000000,28000000,30000000
Profit,5000000,5500000,6000000,6500000
Customers,10000,11000,12000,13000
Employees,450,470,490,500"""
        
        csv_file = tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False)
        csv_file.write(csv_content)
        csv_file.close()
        test_files['csv'] = csv_file.name
        
        # Create an HTML file
        html_content = """<!DOCTYPE html>
<html>
<head><title>Company Report</title></head>
<body>
<h1>Test Corporation Annual Report</h1>
<p>This is a comprehensive annual report for Test Corporation.</p>
<h2>Financial Performance</h2>
<p>Strong financial performance with consistent growth across all metrics.</p>
<h2>Market Position</h2>
<p>Leading position in the banking and financial services sector.</p>
</body>
</html>"""
        
        html_file = tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False)
        html_file.write(html_content)
        html_file.close()
        test_files['html'] = html_file.name
        
        return test_files
    
    def test_file_upload(self):
        """Test file upload functionality"""
        try:
            test_files = self.create_test_files()
            
            # Prepare files for upload
            files = []
            for file_type, file_path in test_files.items():
                files.append(('files', (f'test_{file_type}_file.{file_type}', open(file_path, 'rb'))))
            
            # Upload files
            response = self.session.post(
                f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/upload",
                files=files
            )
            
            # Close file handles
            for _, (_, file_handle) in files:
                file_handle.close()
            
            # Clean up temp files
            for file_path in test_files.values():
                os.unlink(file_path)
            
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                uploaded_files = data.get("uploaded_files", [])
                details = f"Uploaded {len(uploaded_files)} files, Status: {data.get('status')}"
                success = success and len(uploaded_files) > 0
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("File Upload", success, details, data)
            return success
        except Exception as e:
            self.log_test("File Upload", False, f"Exception: {str(e)}")
            return False
    
    def test_get_files(self):
        """Test getting uploaded files"""
        try:
            response = self.session.get(f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/files")
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                files = data.get("files", [])
                details = f"Found {len(files)} uploaded files"
                success = success and len(files) > 0
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("Get Files", success, details, data)
            return success
        except Exception as e:
            self.log_test("Get Files", False, f"Exception: {str(e)}")
            return False
    
    def test_generate_summary(self):
        """Test summary generation with different options"""
        try:
            # Test company summary
            payload = {
                "sources": ["documents"],
                "types": ["company"]
            }
            response = self.session.post(
                f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/generate",
                json=payload
            )
            company_success = response.status_code == 200
            company_data = response.json() if response.status_code == 200 else response.text
            
            # Test financial summary
            payload = {
                "sources": ["documents"],
                "types": ["financial"]
            }
            response = self.session.post(
                f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/generate",
                json=payload
            )
            financial_success = response.status_code == 200
            financial_data = response.json() if response.status_code == 200 else response.text
            
            # Test both summaries
            payload = {
                "sources": ["documents"],
                "types": ["company", "financial"]
            }
            response = self.session.post(
                f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/generate",
                json=payload
            )
            both_success = response.status_code == 200
            both_data = response.json() if response.status_code == 200 else response.text
            
            success = company_success and financial_success and both_success
            
            if success:
                # Store output_id for later tests
                self.output_id = both_data.get("output_id")
                outputs = both_data.get("outputs", {})
                has_company = "company" in outputs
                has_financial = "financial" in outputs
                details = f"Generated summaries - Company: {has_company}, Financial: {has_financial}, Output ID: {self.output_id}"
            else:
                details = f"Company: {company_success}, Financial: {financial_success}, Both: {both_success}"
            
            self.log_test("Generate Summary", success, details, both_data if success else None)
            return success
        except Exception as e:
            self.log_test("Generate Summary", False, f"Exception: {str(e)}")
            return False
    
    def test_get_outputs(self):
        """Test getting list of outputs"""
        try:
            response = self.session.get(f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/outputs")
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                outputs = data.get("outputs", [])
                details = f"Found {len(outputs)} outputs"
                success = success and len(outputs) > 0
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("Get Outputs", success, details, data)
            return success
        except Exception as e:
            self.log_test("Get Outputs", False, f"Exception: {str(e)}")
            return False
    
    def test_get_output_detail(self):
        """Test getting detailed output"""
        try:
            if not hasattr(self, 'output_id') or not self.output_id:
                self.log_test("Get Output Detail", False, "No output_id available from previous test")
                return False
            
            response = self.session.get(
                f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/outputs/{self.output_id}"
            )
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                expected_fields = ["id", "timestamp", "types", "outputs"]
                has_fields = all(field in data for field in expected_fields)
                outputs = data.get("outputs", {})
                has_content = len(outputs) > 0
                details = f"Fields present: {has_fields}, Has content: {has_content}"
                success = success and has_fields and has_content
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("Get Output Detail", success, details, data if success else None)
            return success
        except Exception as e:
            self.log_test("Get Output Detail", False, f"Exception: {str(e)}")
            return False
    
    def test_add_feedback(self):
        """Test adding feedback to output"""
        try:
            if not hasattr(self, 'output_id') or not self.output_id:
                self.log_test("Add Feedback", False, "No output_id available from previous test")
                return False
            
            payload = {
                "feedback": "This is excellent work! The summary is comprehensive and well-structured. The financial analysis provides valuable insights."
            }
            response = self.session.post(
                f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/outputs/{self.output_id}/feedback",
                json=payload
            )
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                expected_fields = ["status", "timestamp", "feedback"]
                has_fields = all(field in data for field in expected_fields)
                correct_status = data.get("status") == "feedback_added"
                details = f"Status: {data.get('status')}, Fields present: {has_fields}"
                success = success and has_fields and correct_status
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("Add Feedback", success, details, data)
            return success
        except Exception as e:
            self.log_test("Add Feedback", False, f"Exception: {str(e)}")
            return False
    
    def test_mock_email(self):
        """Test mock email functionality"""
        try:
            if not hasattr(self, 'output_id') or not self.output_id:
                self.log_test("Mock Email", False, "No output_id available from previous test")
                return False
            
            payload = {
                "to": "test@testcorp.com",
                "cc": ["manager@testcorp.com", "analyst@testcorp.com"],
                "include_files": True
            }
            response = self.session.post(
                f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/outputs/{self.output_id}/email",
                json=payload
            )
            success = response.status_code == 200
            data = response.json() if response.status_code == 200 else response.text
            
            if success:
                expected_fields = ["status", "to", "cc", "timestamp", "message"]
                has_fields = all(field in data for field in expected_fields)
                correct_status = data.get("status") == "email_sent"
                correct_recipient = data.get("to") == payload["to"]
                details = f"Status: {data.get('status')}, To: {data.get('to')}, Fields present: {has_fields}"
                success = success and has_fields and correct_status and correct_recipient
            else:
                details = f"Status: {response.status_code}"
            
            self.log_test("Mock Email", success, details, data)
            return success
        except Exception as e:
            self.log_test("Mock Email", False, f"Exception: {str(e)}")
            return False
    
    def test_error_handling(self):
        """Test error handling for invalid requests"""
        try:
            # Test non-existent SID
            response = self.session.get(f"{self.base_url}/sid/NONEXISTENT/ecis")
            nonexistent_sid_handled = response.status_code in [404, 200]  # 200 with empty list is also valid
            
            # Test non-existent ECI
            response = self.session.get(f"{self.base_url}/sid/{TEST_SID}/eci/9999999999/files")
            nonexistent_eci_handled = response.status_code == 404
            
            # Test non-existent output
            response = self.session.get(f"{self.base_url}/sid/{TEST_SID}/eci/{TEST_ECI}/outputs/nonexistent-id")
            nonexistent_output_handled = response.status_code == 404
            
            success = nonexistent_sid_handled and nonexistent_eci_handled and nonexistent_output_handled
            details = f"Non-existent SID: {nonexistent_sid_handled}, ECI: {nonexistent_eci_handled}, Output: {nonexistent_output_handled}"
            
            self.log_test("Error Handling", success, details)
            return success
        except Exception as e:
            self.log_test("Error Handling", False, f"Exception: {str(e)}")
            return False
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print(f"🚀 Starting comprehensive backend API testing...")
        print(f"📍 Base URL: {self.base_url}")
        print(f"🔍 Test SID: {TEST_SID}")
        print(f"🏢 Test ECI: {TEST_ECI}")
        print("=" * 80)
        
        # Run tests in logical order
        tests = [
            self.test_health_check,
            self.test_get_industries,
            self.test_sid_initialization,
            self.test_eci_creation,
            self.test_eci_validation,
            self.test_get_ecis,
            self.test_file_upload,
            self.test_get_files,
            self.test_generate_summary,
            self.test_get_outputs,
            self.test_get_output_detail,
            self.test_add_feedback,
            self.test_mock_email,
            self.test_error_handling
        ]
        
        passed = 0
        failed = 0
        
        for test in tests:
            try:
                if test():
                    passed += 1
                else:
                    failed += 1
            except Exception as e:
                print(f"❌ FAIL {test.__name__}: Unexpected error: {str(e)}")
                failed += 1
            
            # Small delay between tests
            time.sleep(0.5)
        
        print("=" * 80)
        print(f"📊 Test Results Summary:")
        print(f"✅ Passed: {passed}")
        print(f"❌ Failed: {failed}")
        print(f"📈 Success Rate: {(passed/(passed+failed)*100):.1f}%")
        
        return passed, failed, self.test_results

def main():
    """Main test execution"""
    tester = DocumentSummarizerTester()
    passed, failed, results = tester.run_all_tests()
    
    # Save detailed results
    results_file = "/app/backend_test_results.json"
    with open(results_file, 'w') as f:
        json.dump({
            "summary": {
                "passed": passed,
                "failed": failed,
                "success_rate": passed/(passed+failed)*100 if (passed+failed) > 0 else 0,
                "timestamp": datetime.now().isoformat()
            },
            "detailed_results": results
        }, f, indent=2)
    
    print(f"📄 Detailed results saved to: {results_file}")
    
    return failed == 0  # Return True if all tests passed

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)