#!/usr/bin/env python3
"""
Integration test script to validate the mobile app and Django backend integration.
Run this after starting the Django server to test all endpoints.
"""

import requests
import json
import sys

BASE_URL = 'http://localhost:8000/api'

def test_api():
    print("🧪 Testing Campus Event Management API Integration\n")
    
    # Test 1: Get Events
    print("1️⃣ Testing GET /events/")
    try:
        response = requests.get(f'{BASE_URL}/events/')
        if response.status_code == 200:
            events = response.json()
            print(f"✅ Successfully fetched {len(events.get('results', events))} events")
            if events.get('results'):
                sample_event = events['results'][0]
                event_id = sample_event['id']
                print(f"   Sample event: '{sample_event['title']}' (ID: {event_id})")
            else:
                print("❌ No events found. Please run 'python manage.py seed_sample_data'")
                return False
        else:
            print(f"❌ Failed with status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

    # Test 2: Event Registration
    print("\n2️⃣ Testing POST /events/{id}/register/")
    try:
        # Get first event ID for testing
        events_response = requests.get(f'{BASE_URL}/events/')
        events = events_response.json()
        if events.get('results'):
            event_id = events['results'][0]['id']
            
            # Test student registration
            registration_data = {
                "student": {
                    "college_code": "TEST01",
                    "roll_no": "TEST001",
                    "name": "Test Student Mobile",
                    "email": "teststudent@mobile.test"
                }
            }
            
            response = requests.post(f'{BASE_URL}/events/{event_id}/register/', 
                                   json=registration_data)
            
            if response.status_code in [200, 201]:
                registration = response.json()
                print(f"✅ Successfully registered student (Registration ID: {registration.get('id')})")
                if 'student_id' in registration:
                    print(f"   Student ID returned: {registration['student_id']}")
                    student_id = registration['student_id']
                else:
                    print("⚠️  Warning: student_id not returned in response")
                    student_id = None
            else:
                print(f"❌ Registration failed with status {response.status_code}")
                print(f"   Response: {response.text}")
                student_id = None
        else:
            print("❌ No events available for registration test")
            student_id = None
    except Exception as e:
        print(f"❌ Error: {e}")
        student_id = None

    # Test 3: Student Registrations
    if student_id:
        print("\n3️⃣ Testing GET /registrations/?student_id={id}")
        try:
            response = requests.get(f'{BASE_URL}/registrations/', 
                                  params={'student_id': student_id})
            if response.status_code == 200:
                registrations = response.json()
                print(f"✅ Successfully fetched {len(registrations)} registrations for student")
            else:
                print(f"❌ Failed with status {response.status_code}")
        except Exception as e:
            print(f"❌ Error: {e}")

    # Test 4: Mark Attendance
    if student_id and event_id:
        print("\n4️⃣ Testing POST /events/{id}/attendance/")
        try:
            attendance_data = {"student_id": student_id}
            response = requests.post(f'{BASE_URL}/events/{event_id}/attendance/', 
                                   json=attendance_data)
            if response.status_code in [200, 201]:
                attendance = response.json()
                print(f"✅ Successfully marked attendance (ID: {attendance.get('id')})")
            else:
                print(f"❌ Attendance marking failed with status {response.status_code}")
                print(f"   Response: {response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")

    # Test 5: CORS Headers
    print("\n5️⃣ Testing CORS Headers")
    try:
        response = requests.options(f'{BASE_URL}/events/', 
                                  headers={'Origin': 'http://localhost:19006'})
        cors_headers = response.headers.get('Access-Control-Allow-Origin', 'Not Set')
        if cors_headers:
            print(f"✅ CORS headers configured: {cors_headers}")
        else:
            print("⚠️  Warning: CORS headers not found")
    except Exception as e:
        print(f"❌ Error: {e}")

    print("\n🎉 Integration test completed!")
    print("\n📱 Next Steps:")
    print("1. Start Django backend: cd backend && python manage.py runserver")
    print("2. Start mobile app: cd student-mobile-app && npm run web")
    print("3. Open http://localhost:8081 in browser")
    print("4. Test event registration flow")
    print("5. Check Django Admin at http://localhost:8000/admin/")
    
    return True

if __name__ == "__main__":
    try:
        test_api()
    except KeyboardInterrupt:
        print("\n⏹️  Test interrupted by user")
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        sys.exit(1)
