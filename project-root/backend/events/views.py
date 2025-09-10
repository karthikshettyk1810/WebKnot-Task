from django.db.models import Count, Avg
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAdminUser, AllowAny
from rest_framework.response import Response

from .models import College, Event, Student, Registration, Attendance, Feedback
from .serializers import (
    CollegeSerializer,
    EventSerializer,
    StudentSerializer,
    RegistrationSerializer,
    AttendanceSerializer,
    FeedbackSerializer,
)


class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.select_related('college').all().order_by('-start_time')
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminUser()]
        return [AllowAny()]

    def get_queryset(self):
        qs = super().get_queryset()
        college_id = self.request.query_params.get('college')
        event_type = self.request.query_params.get('type')
        if college_id:
            qs = qs.filter(college_id=college_id)
        if event_type:
            qs = qs.filter(event_type__iexact=event_type)
        return qs

    @action(detail=True, methods=['post'], permission_classes=[AllowAny])
    def register(self, request, pk=None):
        event = self.get_object()
        student_id = request.data.get('student_id')
        student_payload = request.data.get('student')
        if not student_id and not student_payload:
            return Response({'detail': 'student_id or student payload required'}, status=400)

        if student_id:
            student = get_object_or_404(Student, id=student_id)
        else:
            college_code = student_payload.get('college_code')
            college = get_object_or_404(College, code=college_code)
            student, _ = Student.objects.get_or_create(
                college=college,
                roll_no=student_payload.get('roll_no'),
                defaults={
                    'name': student_payload.get('name', ''),
                    'email': student_payload.get('email', ''),
                },
            )
        # Capacity check
        if event.capacity is not None:
            reg_count = Registration.objects.filter(event=event).count()
            if reg_count >= event.capacity:
                return Response({'detail': 'Event capacity reached'}, status=400)

        registration, created = Registration.objects.get_or_create(event=event, student=student)
        serializer = RegistrationSerializer(registration)
        response_data = serializer.data
        # Add student_id for mobile app to store
        response_data['student_id'] = student.id
        return Response(response_data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

    @action(detail=True, methods=['post'], permission_classes=[AllowAny])
    def attendance(self, request, pk=None):
        event = self.get_object()
        registration_id = request.data.get('registration_id')
        student_id = request.data.get('student_id')
        if not registration_id and not student_id:
            return Response({'detail': 'registration_id or student_id required'}, status=400)
        if registration_id:
            registration = get_object_or_404(Registration, id=registration_id, event=event)
        else:
            registration = get_object_or_404(Registration, event=event, student_id=student_id)
        attendance, _ = Attendance.objects.get_or_create(registration=registration)
        return Response(AttendanceSerializer(attendance).data)


class FeedbackViewSet(viewsets.ModelViewSet):
    queryset = Feedback.objects.select_related('registration').all()
    serializer_class = FeedbackSerializer
    http_method_names = ['post', 'get']


@api_view(['GET'])
def registrations_by_student(request):
    student_id = request.query_params.get('student_id')
    # Be lenient: if student_id is missing, return an empty list instead of 400
    if not student_id:
        return Response([], status=200)
    regs = Registration.objects.filter(student_id=student_id).select_related('event', 'student')
    return Response(RegistrationSerializer(regs, many=True).data)


@api_view(['GET'])
def report_popularity(request):
    data = (
        Event.objects.annotate(registrations_count=Count('registration'))
        .values('id', 'title', 'registrations_count')
        .order_by('-registrations_count')
    )
    return Response(list(data))


@api_view(['GET'])
def report_student_participation(request):
    student_id = request.query_params.get('student_id')
    if not student_id:
        return Response({'detail': 'student_id required'}, status=400)
    registrations = Registration.objects.filter(student_id=student_id).count()
    attendance = Attendance.objects.filter(registration__student_id=student_id).count()
    return Response({'student_id': int(student_id), 'registrations': registrations, 'attendance': attendance})


@api_view(['GET'])
def report_top_active_students(request):
    data = (
        Student.objects.annotate(
            registrations_count=Count('registration', distinct=True),
            attended_count=Count('registration__attendance', distinct=True),
            total_activity=Count('registration', distinct=True) + Count('registration__attendance', distinct=True)
        )
        .values('id', 'name', 'email', 'college', 'roll_no', 'registrations_count', 'attended_count', 'total_activity')
        .order_by('-total_activity', '-attended_count', '-registrations_count')[:3]
    )
    return Response(list(data))

from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.http import JsonResponse
from events.services.ai_service import GeminiAIService
import json


@staff_member_required
def ai_summary_view(request):
    """AI-powered summary view for admin dashboard."""
    if request.method == 'GET':
        # Render the AI summary template
        return render(request, 'admin/ai_summary.html', {
            'title': 'AI Event Analysis',
            'opts': {'app_label': 'events', 'verbose_name': 'AI Summary'},
        })
    
    elif request.method == 'POST':
        # Generate AI summary via AJAX
        try:
            ai_service = GeminiAIService()
            summary = ai_service.generate_ai_summary()
            return JsonResponse({
                'success': True,
                'summary': summary,
                'timestamp': timezone.now().isoformat()
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            }, status=500)
