# Report Queries (SQL and ORM)

- Total registrations per event (SQL)
```sql
SELECT e.id, e.title, COUNT(r.id) AS registrations
FROM events_event e
LEFT JOIN events_registration r ON r.event_id = e.id
GROUP BY e.id, e.title
ORDER BY registrations DESC;
```

- Attendance percentage per event (SQL)
```sql
SELECT e.id, e.title,
       COUNT(r.id) AS registrations,
       COUNT(a.id) AS attendance,
       CASE WHEN COUNT(r.id)=0 THEN 0
            ELSE ROUND(100.0 * COUNT(a.id) / COUNT(r.id), 2)
       END AS attendance_percentage
FROM events_event e
LEFT JOIN events_registration r ON r.event_id = e.id
LEFT JOIN events_attendance a ON a.registration_id = r.id
GROUP BY e.id, e.title
ORDER BY attendance_percentage DESC;
```

- Average feedback score per event (SQL)
```sql
SELECT e.id, e.title, ROUND(AVG(f.rating), 2) AS avg_rating
FROM events_event e
LEFT JOIN events_registration r ON r.event_id = e.id
LEFT JOIN events_feedback f ON f.registration_id = r.id
GROUP BY e.id, e.title
ORDER BY avg_rating DESC NULLS LAST;
```

- Top 3 most active students (SQL)
```sql
SELECT s.id, s.name, s.email, COUNT(a.id) AS attended
FROM events_student s
JOIN events_registration r ON r.student_id = s.id
LEFT JOIN events_attendance a ON a.registration_id = r.id
GROUP BY s.id, s.name, s.email
ORDER BY attended DESC
LIMIT 3;
```

- Filter by event_type (ORM example)
```python
Event.objects.filter(event_type__iexact="Workshop")
```

- Django ORM equivalents
```python
from django.db.models import Count, Avg, Q

# Total registrations per event
Event.objects.annotate(registrations=Count('registration')).order_by('-registrations')

# Attendance percentage
from django.db.models import F
qs = Event.objects.annotate(
    registrations=Count('registration'),
    attendance=Count('registration__attendance')
)
# Compute percentage in Python per row to avoid DB-specific ROUND

# Average feedback per event
Event.objects.annotate(avg_rating=Avg('registration__feedback__rating')).order_by('-avg_rating')

# Top 3 active students
Student.objects.annotate(attended=Count('registration__attendance')).order_by('-attended')[:3]
```
