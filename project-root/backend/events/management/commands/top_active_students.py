from django.core.management.base import BaseCommand
from django.db.models import Count
from events.models import Student, College


class Command(BaseCommand):
    help = 'Display top active students (by registrations and attendance)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=10,
            help='Number of top students to display (default: 10)'
        )

    def handle(self, *args, **options):
        limit = options['limit']
        
        # Get top active students
        students = (
            Student.objects.annotate(
                registrations_count=Count('registration', distinct=True),
                attended_count=Count('registration__attendance', distinct=True),
                total_activity=Count('registration', distinct=True) + Count('registration__attendance', distinct=True)
            )
            .select_related('college')
            .order_by('-total_activity', '-attended_count', '-registrations_count')[:limit]
        )
        
        self.stdout.write(
            self.style.SUCCESS(f'\n🏆 TOP {limit} ACTIVE STUDENTS REPORT')
        )
        self.stdout.write('=' * 80)
        
        if not students:
            self.stdout.write(self.style.WARNING('No students found.'))
            return
        
        # Header
        header = f"{'Rank':<4} {'Name':<20} {'Roll No':<12} {'College':<15} {'Reg.':<5} {'Att.':<5} {'Total':<5}"
        self.stdout.write(self.style.HTTP_INFO(header))
        self.stdout.write('-' * 80)
        
        # Data rows
        for i, student in enumerate(students, 1):
            registrations = student.registrations_count
            attended = student.attended_count
            total = student.total_activity
            
            # Color coding based on activity level
            if total >= 5:
                style = self.style.SUCCESS  # Green for highly active
            elif total >= 3:
                style = self.style.WARNING  # Yellow for moderately active
            else:
                style = self.style.HTTP_INFO  # Blue for less active
            
            row = f"{i:<4} {student.name[:19]:<20} {student.roll_no:<12} {student.college.code:<15} {registrations:<5} {attended:<5} {total:<5}"
            self.stdout.write(style(row))
        
        self.stdout.write('\n' + '=' * 80)
        self.stdout.write(
            f"📊 Legend: Reg. = Registrations, Att. = Attendance, Total = Combined Activity"
        )
        self.stdout.write(
            f"💡 Tip: Students with higher attendance rates show better engagement!"
        )
