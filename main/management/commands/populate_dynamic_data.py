from django.core.management.base import BaseCommand
from main.models import PersonalInfo, Skill, Service, SiteConfiguration, Expertise

class Command(BaseCommand):
    help = 'Populate dynamic data for the portfolio website'

    def handle(self, *args, **options):
        self.stdout.write('🚀 Populating dynamic data...\n')
        
        # Create Personal Info
        self.create_personal_info()
        
        # Create Skills
        self.create_skills()
        
        # Remove default services (they are now manual)
        self.remove_default_services()

        # Create Expertise
        self.create_expertise()

        # Create Site Configuration
        self.create_site_config()
        
        self.stdout.write(
            self.style.SUCCESS(
                '\n✅ Successfully populated all dynamic data!'
            )
        )

    def create_personal_info(self):
        """Create personal information"""
        if not PersonalInfo.objects.filter(is_active=True).exists():
            personal_info = PersonalInfo.objects.create(
                name='Prasiddha Regmi',
                title='Full Stack Web Application Developer',
                bio='Passionate full-stack developer with expertise in Python, Django, and modern web technologies. I love creating innovative solutions and bringing ideas to life through code.',
                email='regmisailesh9999@gmail.com',
                phone='+977-9863144095',
                location='Kohalpur-10 Banke',
                linkedin_url='https://www.linkedin.com/in/prasiddha-regmi-693763211/',
                github_url='https://github.com/Prasiddha9999',
                is_active=True
            )
            self.stdout.write('✓ Created Personal Information')
        else:
            self.stdout.write('• Personal Information already exists')

    def create_skills(self):
        """Create skills data"""
        skills_data = [
            # Technical Skills
            {'name': 'Python', 'skill_type': 'technical', 'proficiency': 90, 'icon': 'fab fa-python', 'order': 1},
            {'name': 'Django Framework', 'skill_type': 'technical', 'proficiency': 85, 'icon': 'fas fa-code', 'order': 2},
            {'name': 'HTML, CSS, JavaScript', 'skill_type': 'technical', 'proficiency': 80, 'icon': 'fab fa-html5', 'order': 3},
            {'name': 'SQL / NoSQL', 'skill_type': 'technical', 'proficiency': 75, 'icon': 'fas fa-database', 'order': 4},
            {'name': 'C, Java, C#', 'skill_type': 'technical', 'proficiency': 70, 'icon': 'fas fa-code', 'order': 5},
            {'name': 'AI, Data Science, ML, DL', 'skill_type': 'technical', 'proficiency': 65, 'icon': 'fas fa-brain', 'order': 6},
            {'name': 'Azure, AWS', 'skill_type': 'technical', 'proficiency': 60, 'icon': 'fas fa-cloud', 'order': 7},
            
            # Soft Skills
            {'name': 'Communication', 'skill_type': 'soft', 'proficiency': 90, 'icon': 'fas fa-comments', 'order': 1},
            {'name': 'Problem Solving', 'skill_type': 'soft', 'proficiency': 85, 'icon': 'fas fa-lightbulb', 'order': 2},
            {'name': 'Leadership', 'skill_type': 'soft', 'proficiency': 80, 'icon': 'fas fa-users', 'order': 3},
            {'name': 'Time Management', 'skill_type': 'soft', 'proficiency': 85, 'icon': 'fas fa-clock', 'order': 4},
            {'name': 'Research', 'skill_type': 'soft', 'proficiency': 80, 'icon': 'fas fa-search', 'order': 5},
            
            # Languages
            {'name': 'English', 'skill_type': 'language', 'proficiency': 90, 'icon': 'fas fa-language', 'order': 1},
            {'name': 'Hindi', 'skill_type': 'language', 'proficiency': 85, 'icon': 'fas fa-language', 'order': 2},
            {'name': 'Nepali', 'skill_type': 'language', 'proficiency': 100, 'icon': 'fas fa-language', 'order': 3},
            
            # Tools
            {'name': 'Git & GitHub', 'skill_type': 'tool', 'proficiency': 85, 'icon': 'fab fa-git-alt', 'order': 1},
            {'name': 'VS Code', 'skill_type': 'tool', 'proficiency': 90, 'icon': 'fas fa-code', 'order': 2},
            {'name': 'Docker', 'skill_type': 'tool', 'proficiency': 70, 'icon': 'fab fa-docker', 'order': 3},
            {'name': 'PostgreSQL', 'skill_type': 'tool', 'proficiency': 75, 'icon': 'fas fa-database', 'order': 4},
        ]
        
        created_count = 0
        for skill_data in skills_data:
            skill, created = Skill.objects.get_or_create(
                name=skill_data['name'],
                skill_type=skill_data['skill_type'],
                defaults=skill_data
            )
            if created:
                created_count += 1
        
        self.stdout.write(f'✓ Created {created_count} skills')

    def remove_default_services(self):
        """Remove default services - they are now manual"""
        # Remove old default services
        default_service_names = [
            'Web Development',
            'API Development',
            'Database Design',
            'UI/UX Design'
        ]

        deleted_count = 0
        for service_name in default_service_names:
            # Try to delete by old title field (if it exists) or new service_name field
            deleted = Service.objects.filter(service_name=service_name).delete()[0]
            if deleted == 0:
                # Try old title field for backward compatibility
                try:
                    deleted = Service.objects.filter(title=service_name).delete()[0]
                except:
                    pass
            deleted_count += deleted

        if deleted_count > 0:
            self.stdout.write(f'✓ Removed {deleted_count} default services')
        else:
            self.stdout.write('• No default services to remove')

    def create_expertise(self):
        """Create expertise data for typing animation"""
        expertise_data = [
            {'text': 'Full Stack Developer', 'order': 1},
            {'text': 'Python Expert', 'order': 2},
            {'text': 'Django Specialist', 'order': 3},
            {'text': 'Web Application Developer', 'order': 4},
            {'text': 'Database Designer', 'order': 5},
            {'text': 'API Developer', 'order': 6},
            {'text': 'Problem Solver', 'order': 7},
            {'text': 'Tech Enthusiast', 'order': 8},
        ]

        created_count = 0
        for expertise_item in expertise_data:
            expertise, created = Expertise.objects.get_or_create(
                text=expertise_item['text'],
                defaults=expertise_item
            )
            if created:
                created_count += 1

        self.stdout.write(f'✓ Created {created_count} expertise items')

    def create_site_config(self):
        """Create site configuration"""
        if not SiteConfiguration.objects.filter(is_active=True).exists():
            site_config = SiteConfiguration.objects.create(
                site_title='Prasiddha Regmi - Portfolio',
                site_description='Full Stack Web Developer specializing in Python, Django, and modern web technologies.',
                hero_title='Hi, I\'m Prasiddha Regmi',
                hero_subtitle='Full Stack Web Application Developer',
                hero_description='I create innovative web solutions using cutting-edge technologies. Let\'s build something amazing together!',
                footer_text='© 2024 Prasiddha Regmi. All rights reserved.',
                primary_color='#6c63ff',
                secondary_color='#ff6b9d',
                is_active=True
            )
            self.stdout.write('✓ Created Site Configuration')
        else:
            self.stdout.write('• Site Configuration already exists')
