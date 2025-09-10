## Campus Event Management Platform - Design Document 

### Overview
Focusing on API endpoint Communications

### Data to Track
- Colleges, Students
- Events (type, schedule, capacity)
- Registrations (link student ↔ event, unique)
- Attendance (check-in per registration)
- Feedback (rating 1-5, comments)

### ER Diagram 

Basic Implementation of Idea

```
College (id, name, code)
   1 ──── *
Student (id, college_id, roll_no, name, email)

College (id) 1 ──── * Event (id, college_id, title, type, start_time, end_time, capacity)

Event (id) 1 ──── * Registration (id, event_id, student_id, registered_at)
Student (id) 1 ──── * Registration (id, event_id, student_id)

Registration (id) 1 ──── 1 Attendance (id, registration_id, checked_in_at)
Registration (id) 1 ──── 1 Feedback (id, registration_id, rating, comments)
```

### Tables (sketch)

Here we are using the sqlite.db of Django for storing the table data

- colleges(id PK, name, code UNIQUE)
- events(id PK, college_id FK, title, description, event_type, start_time, end_time, capacity, created_at)
- students(id PK, college_id FK, roll_no, name, email, UNIQUE(college_id, roll_no))
- registrations(id PK, event_id FK, student_id FK, registered_at, UNIQUE(event_id, student_id))
- attendance(id PK, registration_id UNIQUE FK, checked_in_at)
- feedback(id PK, registration_id UNIQUE FK, rating, comments)

### API Design

Multiple API endpoints for multiple sections eg(admin/events,etc ...)

- POST /api/events/ (admin, JWT)
- GET /api/events/?college=<id>&type=<str>&page=<n>
- POST /api/events/{id}/register/ { student_id | {college_code, roll_no, name, email} }
- POST /api/events/{id}/attendance/ { registration_id | student_id } (idempotent)
- POST /api/feedback/ { registration_id, rating(1-5), comments }
- GET /api/reports/popularity/ → [{ event_id, title, registrations }]
- GET /api/reports/student-participation/?student_id= → { student_id, registrations, attendance }
- GET /api/reports/top-active-students/ → top 3 by attendance

## Sample API checking through JSON request
## Can also make use of Postman API

Sample response: GET /api/events/
```
{
  "count": 120,
  "next": null,
  "previous": null,
  "results": [
    {"id": 1, "title": "Intro to ML", "event_type": "Workshop", "start_time": "...", "end_time": "...", "college": 2}
  ]
}
```

### Workflows (ASCII sequences)
Registration → Attendance → Reporting
```
Student -> API: GET /api/events
Student -> API: POST /api/events/{id}/register
API -> DB: create/find Student, create Registration
API -> Student: 201 {registration_id}

Student -> API: POST /api/events/{id}/attendance {registration_id}
API -> DB: create Attendance if not exists
API -> Student: 200 {checked_in_at}

Admin -> API: GET /api/reports/popularity
API -> DB: aggregate counts
API -> Admin: 200 [ ... ]
```

### Assumptions & Edge Cases
- Duplicate registration prevented via UNIQUE(event_id, student_id)
- Event capacity optional; enforce if provided
- Cancelled events excluded from registration (future flag, not MVP)
- Missing feedback allowed; single feedback per registration
- Idempotent attendance: repeat check-ins return same record

### Scale Notes
- 50 colleges × 500 students × 20 events/sem ≈ 500k registrations/sem
- Indexes: (event_id, student_id), (college_id, roll_no), event_type filter
- Paginate lists, selective prefetch/select_related in views

### Security
- JWT for admin-create endpoints; student flows open or tokenized later
- CORS allow localhost:3000 for student app
- Environment-based DB credentials; do not commit secrets

### Non-goals (MVP)
- Payments, QR generator, email delivery, complex roles

