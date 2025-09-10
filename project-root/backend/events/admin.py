from django.contrib import admin
from django.urls import path
from django.shortcuts import render
from django.http import HttpResponse
from django.db.models import Count
from .models import College, Event, Student, Registration, Attendance, Feedback
from .views import report_top_active_students


@admin.register(College)
class CollegeAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "college", "event_type", "start_time", "end_time", "capacity")
    list_filter = ("event_type", "college")
    search_fields = ("title", "description")


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("roll_no", "name", "email", "college", "get_registrations_count", "get_attendance_count")
    list_filter = ("college",)
    search_fields = ("roll_no", "name", "email")
    
    def get_registrations_count(self, obj):
        return obj.registration_set.count()
    get_registrations_count.short_description = 'Registrations'
    
    def get_attendance_count(self, obj):
        return obj.registration_set.filter(attendance__isnull=False).count()
    get_attendance_count.short_description = 'Attended'
    
    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('registration_set__attendance')


@admin.register(Registration)
class RegistrationAdmin(admin.ModelAdmin):
    list_display = ("event", "student", "registered_at")
    list_filter = ("event", "student")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("registration", "checked_in_at")
    list_filter = ("registration__event",)


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("get_event", "get_student", "rating", "get_short_comments", "get_registration_date")
    list_filter = ("rating", "registration__event__event_type", "registration__event__college")
    search_fields = ("registration__student__name", "registration__event__title", "comments")
    readonly_fields = ("registration",)
    
    def get_event(self, obj):
        return obj.registration.event.title
    get_event.short_description = 'Event'
    get_event.admin_order_field = 'registration__event__title'
    
    def get_student(self, obj):
        return f"{obj.registration.student.name} ({obj.registration.student.roll_no})"
    get_student.short_description = 'Student'
    get_student.admin_order_field = 'registration__student__name'
    
    def get_short_comments(self, obj):
        if obj.comments:
            return obj.comments[:50] + '...' if len(obj.comments) > 50 else obj.comments
        return '-'
    get_short_comments.short_description = 'Comments'
    
    def get_registration_date(self, obj):
        return obj.registration.registered_at.strftime('%Y-%m-%d %H:%M')
    get_registration_date.short_description = 'Registered At'
    get_registration_date.admin_order_field = 'registration__registered_at'


# Enhance admin site header
admin.site.site_header = "Campus Event Management System"
admin.site.site_title = "Event Admin"
admin.site.index_title = "Welcome to Event Administration"

# Register your models here.
