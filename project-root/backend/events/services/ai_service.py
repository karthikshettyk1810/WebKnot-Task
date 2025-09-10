"""
AI Service for generating event summaries using Google's Gemini API.
"""

import google.generativeai as genai
from django.conf import settings
from django.utils import timezone
from django.db import models
from events.models import Event, Student, Registration, Feedback
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class GeminiAIService:
    """Service class to handle Gemini AI API interactions for event analysis."""
    
    def __init__(self):
        """Initialize the Gemini AI service with API key."""
        api_key = settings.GEMINI_API_KEY
        if not api_key:
            raise ValueError("GEMINI_API_KEY not configured in Django settings")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def get_event_data_summary(self) -> Dict[str, Any]:
        """Get comprehensive event data for AI analysis."""
        try:
            # Get all events with related data
            events = Event.objects.prefetch_related(
                'registration_set',
                'registration_set__student',
                'registration_set__feedback'
            ).all()
            
            # Prepare comprehensive data
            now = timezone.now()
            event_data = {
                'total_events': events.count(),
                'upcoming_events': events.filter(start_time__gte=now).count(),
                'past_events': events.filter(start_time__lt=now).count(),
                'events': []
            }
            
            for event in events:
                registrations = event.registration_set.all()
                # Get feedbacks through registrations
                feedbacks = []
                for reg in registrations:
                    try:
                        feedbacks.append(reg.feedback)
                    except Feedback.DoesNotExist:
                        pass
                
                event_info = {
                    'title': event.title,
                    'description': event.description,
                    'start_time': event.start_time.isoformat(),
                    'end_time': event.end_time.isoformat(),
                    'event_type': event.event_type,
                    'college': str(event.college),
                    'capacity': event.capacity,
                    'registration_count': registrations.count(),
                    'feedback_count': len(feedbacks),
                    'average_rating': sum(f.rating for f in feedbacks) / len(feedbacks) if feedbacks else 0,
                    'status': 'upcoming' if event.start_time >= now else 'completed',
                    'attendees': [reg.student.name for reg in registrations],
                    'feedback_summary': {
                        'total_feedback': len(feedbacks),
                        'average_rating': sum(f.rating for f in feedbacks) / len(feedbacks) if feedbacks else 0,
                        'ratings_distribution': {
                            '5_stars': sum(1 for f in feedbacks if f.rating == 5),
                            '4_stars': sum(1 for f in feedbacks if f.rating == 4),
                            '3_stars': sum(1 for f in feedbacks if f.rating == 3),
                            '2_stars': sum(1 for f in feedbacks if f.rating == 2),
                            '1_star': sum(1 for f in feedbacks if f.rating == 1),
                        }
                    }
                }
                event_data['events'].append(event_info)
            
            # Add general statistics
            total_students = Student.objects.count()
            total_registrations = Registration.objects.count()
            total_feedback = Feedback.objects.count()
            
            event_data.update({
                'total_students': total_students,
                'total_registrations': total_registrations,
                'total_feedback': total_feedback,
                'average_registrations_per_event': total_registrations / max(event_data['total_events'], 1),
                'feedback_participation_rate': (total_feedback / max(total_registrations, 1)) * 100,
            })
            
            return event_data
            
        except Exception as e:
            logger.error(f"Error gathering event data: {str(e)}")
            raise
    
    def generate_ai_summary(self) -> str:
        """Generate AI-powered summary and insights about events."""
        try:
            # Get comprehensive event data
            event_data = self.get_event_data_summary()
            
            # Create detailed prompt for Gemini
            prompt = f"""
            As an expert event management analyst, please provide a comprehensive summary and insights based on the following event management system data:

            **SYSTEM OVERVIEW:**
            - Total Events: {event_data['total_events']}
            - Upcoming Events: {event_data['upcoming_events']}
            - Past Events: {event_data['past_events']}
            - Total Students: {event_data['total_students']}
            - Total Registrations: {event_data['total_registrations']}
            - Total Feedback: {event_data['total_feedback']}
            - Average Registrations per Event: {event_data['average_registrations_per_event']:.2f}
            - Feedback Participation Rate: {event_data['feedback_participation_rate']:.1f}%

            **DETAILED EVENT DATA:**
            {self._format_events_for_prompt(event_data['events'])}

            Please provide:
            1. **Executive Summary**: Overall health of the event management system
            2. **Event Performance Analysis**: Which events are most successful and why
            3. **Student Engagement Insights**: Patterns in student participation and feedback
            4. **Recommendations**: Actionable suggestions for improving event management
            5. **Key Metrics Highlights**: Most important statistics and trends
            6. **Risk Analysis**: Any concerning patterns or areas needing attention

            Format your response in a professional, actionable manner suitable for event managers and administrators.
            Use markdown formatting for better readability.
            """
            
            # Generate content using Gemini
            response = self.model.generate_content(prompt)
            
            return response.text
            
        except Exception as e:
            logger.error(f"Error generating AI summary: {str(e)}")
            return f"Error generating AI summary: {str(e)}"
    
    def _format_events_for_prompt(self, events: list) -> str:
        """Format events data for the AI prompt."""
        formatted_events = []
        
        for i, event in enumerate(events, 1):
            event_text = f"""
            Event #{i}: {event['title']}
            - Start Time: {event['start_time']}
            - End Time: {event['end_time']}
            - Type: {event['event_type']}
            - College: {event['college']}
            - Capacity: {event['capacity']} | Registered: {event['registration_count']}
            - Status: {event['status']}
            - Average Rating: {event['feedback_summary']['average_rating']:.1f}/5.0
            - Feedback Count: {event['feedback_count']}
            - Description: {event['description'][:200]}{'...' if len(event['description']) > 200 else ''}
            """
            
            # Add rating distribution if there's feedback
            if event['feedback_count'] > 0:
                event_text += f"""
            - Rating Distribution: 5★({event['feedback_summary']['ratings_distribution']['5_stars']}) 4★({event['feedback_summary']['ratings_distribution']['4_stars']}) 3★({event['feedback_summary']['ratings_distribution']['3_stars']}) 2★({event['feedback_summary']['ratings_distribution']['2_stars']}) 1★({event['feedback_summary']['ratings_distribution']['1_star']})
                """
            
            formatted_events.append(event_text)
        
        return '\n'.join(formatted_events)

