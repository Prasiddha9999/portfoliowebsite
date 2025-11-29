from django.core.management.base import BaseCommand
from django.db import models
from main.models import Skill
import re


class Command(BaseCommand):
    help = 'Split combined skills (e.g., "AI, Data Science, ML, DL") into separate entries'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without making changes',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be made\n'))
        
        # Skills that need to be split
        skills_to_split = [
            {
                'name': 'AI, Data Science, ML, DL',
                'split_by': [','],
                'new_names': ['AI', 'Data Science', 'ML', 'DL'],
                'image_urls': {
                    'AI': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/openai.svg',
                    'Data Science': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/datacamp.svg',
                    'ML': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/tensorflow.svg',
                    'DL': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/pytorch.svg',
                }
            },
            {
                'name': 'C, Java, C#',
                'split_by': [','],
                'new_names': ['C', 'Java', 'C#'],
                'image_urls': {
                    'C': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/c.svg',
                    'Java': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/java.svg',
                    'C#': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/csharp.svg',
                }
            },
            {
                'name': 'HTML, CSS, JavaScript',
                'split_by': [','],
                'new_names': ['HTML', 'CSS', 'JavaScript'],
                'image_urls': {
                    'HTML': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/html5.svg',
                    'CSS': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/css3.svg',
                    'JavaScript': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/javascript.svg',
                }
            },
            {
                'name': 'SQL / NoSQL',
                'split_by': ['/', ' / '],
                'new_names': ['SQL', 'NoSQL'],
                'image_urls': {
                    'SQL': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/mysql.svg',
                    'NoSQL': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/mongodb.svg',
                }
            },
            {
                'name': 'Azure, AWS',
                'split_by': [','],
                'new_names': ['Azure', 'AWS'],
                'image_urls': {
                    'Azure': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/microsoftazure.svg',
                    'AWS': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/amazonaws.svg',
                }
            },
            {
                'name': 'Git & GitHub',
                'split_by': ['&', ' & '],
                'new_names': ['Git', 'GitHub'],
                'image_urls': {
                    'Git': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/git.svg',
                    'GitHub': 'https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/github.svg',
                }
            },
        ]

        total_created = 0
        total_deleted = 0

        for split_config in skills_to_split:
            old_name = split_config['name']
            new_names = split_config['new_names']
            image_urls = split_config.get('image_urls', {})
            
            try:
                # Find the skill to split
                old_skill = Skill.objects.get(name=old_name)
                
                self.stdout.write(f'\nProcessing: "{old_name}"')
                self.stdout.write(f'   Type: {old_skill.get_skill_type_display()}')
                self.stdout.write(f'   Will split into: {", ".join(new_names)}')
                
                if not dry_run:
                    # Get the highest order for this skill type to place new skills after existing ones
                    max_order = Skill.objects.filter(skill_type=old_skill.skill_type).aggregate(
                        max_order=models.Max('order')
                    )['max_order'] or 0
                    
                    # Create new separate skills
                    created_skills = []
                    for idx, new_name in enumerate(new_names):
                        # Check if skill already exists
                        existing = Skill.objects.filter(name=new_name, skill_type=old_skill.skill_type).first()
                        
                        if existing:
                            self.stdout.write(self.style.WARNING(f'   [WARNING] "{new_name}" already exists, skipping'))
                            continue
                        
                        # Create new skill with same properties as old one
                        new_skill = Skill.objects.create(
                            name=new_name,
                            skill_type=old_skill.skill_type,
                            proficiency=old_skill.proficiency,
                            icon=old_skill.icon,
                            image_url=image_urls.get(new_name, old_skill.image_url),
                            image=old_skill.image,
                            description=old_skill.description,
                            order=max_order + idx + 1,
                            is_active=old_skill.is_active,
                        )
                        created_skills.append(new_skill)
                        self.stdout.write(self.style.SUCCESS(f'   [OK] Created: "{new_name}"'))
                        total_created += 1
                    
                    # Delete the old combined skill
                    old_skill.delete()
                    self.stdout.write(self.style.SUCCESS(f'   [OK] Deleted: "{old_name}"'))
                    total_deleted += 1
                else:
                    self.stdout.write(self.style.WARNING('   [DRY RUN] Would create and delete'))
                    
            except Skill.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'   [WARNING] Skill "{old_name}" not found, skipping'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'   [ERROR] Error processing "{old_name}": {str(e)}'))

        # Summary
        self.stdout.write('\n' + '='*50)
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN COMPLETE - No changes were made'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Successfully created {total_created} new skills'))
            self.stdout.write(self.style.SUCCESS(f'Successfully deleted {total_deleted} combined skills'))
        
        self.stdout.write('='*50)

