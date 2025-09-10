from django.db import models


class College(models.Model):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"


class Event(models.Model):
    college = models.ForeignKey(College, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    event_type = models.CharField(max_length=50)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    capacity = models.PositiveIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.title} @ {self.college.code}"


class Student(models.Model):
    college = models.ForeignKey(College, on_delete=models.CASCADE)
    roll_no = models.CharField(max_length=50)
    name = models.CharField(max_length=255)
    email = models.EmailField()

    class Meta:
        unique_together = ("college", "roll_no")

    def __str__(self) -> str:
        return f"{self.roll_no} - {self.name}"


class Registration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("event", "student")

    def __str__(self) -> str:
        return f"{self.student_id}->{self.event_id}"


class Attendance(models.Model):
    registration = models.OneToOneField(Registration, on_delete=models.CASCADE)
    checked_in_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"Attendance {self.registration_id}"


class Feedback(models.Model):
    registration = models.OneToOneField(Registration, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comments = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"Feedback {self.registration_id}: {self.rating}"

from django.db import models

# Create your models here.
