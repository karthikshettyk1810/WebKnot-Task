from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EventViewSet, FeedbackViewSet, report_popularity, report_student_participation, report_top_active_students, registrations_by_student

router = DefaultRouter()
router.register(r'events', EventViewSet, basename='event')
router.register(r'feedback', FeedbackViewSet, basename='feedback')

urlpatterns = [
    path('', include(router.urls)),
    path('reports/popularity/', report_popularity),
    path('reports/student-participation/', report_student_participation),
    path('reports/top-active-students/', report_top_active_students),
    path('registrations/', registrations_by_student),
]


