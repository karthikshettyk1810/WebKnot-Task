import random
from datetime import timedelta, datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import College, Student, Event, Registration, Attendance, Feedback


class Command(BaseCommand):
    help = "Seed sample data: 3 colleges, 10 students each, 10 events, random regs, attendance, feedback"

    def handle(self, *args, **options):
        now = timezone.now()
        colleges = []
        for i in range(1, 4):
            college, _ = College.objects.get_or_create(code=f"C{i}", defaults={"name": f"College {i}"})
            colleges.append(college)

        students = []
        for college in colleges:
            for num in range(1, 11):
                student, _ = Student.objects.get_or_create(
                    college=college,
                    roll_no=f"R{num:03d}",
                    defaults={"name": f"Student {college.code}-{num}", "email": f"s{college.code.lower()}{num}@example.com"},
                )
                students.append(student)

        events = []
        types = ["Workshop", "Seminar", "Hackathon", "Fest"]
        for i in range(1, 11):
            college = random.choice(colleges)
            start = now + timedelta(days=i)
            end = start + timedelta(hours=2)
            event, _ = Event.objects.get_or_create(
                college=college,
                title=f"Event {i}",
                defaults={
                    "description": "Sample event",
                    "event_type": random.choice(types),
                    "start_time": start,
                    "end_time": end,
                    "capacity": random.choice([None, 50, 100]),
                },
            )
            events.append(event)

        regs = []
        for event in events:
            sample_students = random.sample(students, k=random.randint(5, 20))
            for s in sample_students:
                reg, _ = Registration.objects.get_or_create(event=event, student=s)
                regs.append(reg)

        for reg in random.sample(regs, k=max(1, len(regs)//2)):
            Attendance.objects.get_or_create(registration=reg)
            if random.random() < 0.6:
                Feedback.objects.get_or_create(registration=reg, defaults={"rating": random.randint(3, 5), "comments": "Good"})

        self.stdout.write(self.style.SUCCESS("Seed data created."))


