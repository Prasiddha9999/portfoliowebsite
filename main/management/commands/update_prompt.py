from django.core.management.base import BaseCommand
from django.conf import settings
from main.models import (
    PersonalInfo, About, Skill, Project, Experience, Education, Interest
)
import json
import os
import re


class Command(BaseCommand):
    help = 'Update PORTFOLIO_DATA in agent.py with latest data from database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be updated without making changes',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be made\n'))
        
        # Path to agent.py file
        agent_file_path = os.path.join(settings.BASE_DIR, 'myportfolioagent', 'agent.py')
        
        if not os.path.exists(agent_file_path):
            self.stdout.write(self.style.ERROR(f'ERROR: agent.py file not found at: {agent_file_path}'))
            return
        
        # Fetch data from database
        self.stdout.write('Fetching data from database...')
        portfolio_data = self.build_portfolio_data()
        
        if not portfolio_data:
            self.stdout.write(self.style.ERROR('ERROR: No active data found in database'))
            return
        
        # Convert to JSON string with proper formatting
        portfolio_json = json.dumps(portfolio_data, indent=4, ensure_ascii=False)
        
        if dry_run:
            self.stdout.write(self.style.SUCCESS('\n=== PORTFOLIO_DATA (Preview) ==='))
            self.stdout.write(portfolio_json[:500] + '...\n')
            self.stdout.write(self.style.WARNING('\nDRY RUN: Would update agent.py with above data'))
            return
        
        # Read the current agent.py file
        self.stdout.write('Reading agent.py file...')
        with open(agent_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Find and replace PORTFOLIO_DATA
        # Find the line with PORTFOLIO_DATA = {
        lines = content.split('\n')
        start_idx = None
        end_idx = None
        brace_count = 0
        
        for i, line in enumerate(lines):
            # Check for PORTFOLIO_DATA = { pattern (brace can be on same line or next)
            if 'PORTFOLIO_DATA' in line and '=' in line:
                if '{' in line:
                    start_idx = i
                    brace_count = line.count('{') - line.count('}')
                    break
                elif i + 1 < len(lines) and '{' in lines[i + 1]:
                    # Opening brace on next line
                    start_idx = i + 1
                    brace_count = lines[i + 1].count('{') - lines[i + 1].count('}')
                    break
                else:
                    # PORTFOLIO_DATA = found, brace might be later
                    start_idx = i
                    brace_count = 0
                    # Look for opening brace in next few lines
                    for j in range(i + 1, min(i + 5, len(lines))):
                        if '{' in lines[j]:
                            start_idx = j
                            brace_count = lines[j].count('{') - lines[j].count('}')
                            break
                    if brace_count >= 0:
                        break
        
        if start_idx is None:
            self.stdout.write(self.style.ERROR('ERROR: Could not find PORTFOLIO_DATA = { in agent.py'))
            # Debug: show first few lines that contain PORTFOLIO_DATA
            debug_lines = [(i, l.strip()) for i, l in enumerate(lines) if 'PORTFOLIO_DATA' in l][:3]
            for idx, line in debug_lines:
                self.stdout.write(f'  Line {idx + 1}: {line[:80]}')
            return
        
        # Find the closing brace
        for i in range(start_idx + 1, len(lines)):
            brace_count += lines[i].count('{') - lines[i].count('}')
            if brace_count == 0:
                end_idx = i
                break
        
        if end_idx is None:
            self.stdout.write(self.style.ERROR('ERROR: Could not find closing brace for PORTFOLIO_DATA'))
            return
        
        # Replace the section
        # Build new content
        new_lines = lines[:start_idx]
        new_lines.append('PORTFOLIO_DATA = {')
        # Add each line of JSON - portfolio_json already has proper indentation
        # We need to add 4 spaces to each line to match Python dict indentation
        for json_line in portfolio_json.split('\n'):
            if json_line.strip():  # Skip empty lines
                # Add 4 spaces indentation (Python dict style)
                new_lines.append('    ' + json_line)
            elif json_line == '':  # Preserve empty lines
                new_lines.append('')
        new_lines.append('}')
        new_lines.extend(lines[end_idx + 1:])
        
        new_content = '\n'.join(new_lines)
        
        # Write back to file
        if new_content != content:
            self.stdout.write('Writing updated data to agent.py...')
            with open(agent_file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            self.stdout.write(self.style.SUCCESS('\nSUCCESS: Updated PORTFOLIO_DATA in agent.py with latest database data!'))
        else:
            self.stdout.write(self.style.ERROR('\nERROR: Could not find PORTFOLIO_DATA section in agent.py'))
            self.stdout.write('Please check the file structure.')

    def build_portfolio_data(self):
        """Build PORTFOLIO_DATA dictionary from database"""
        portfolio_data = {}
        
        # Personal Info
        personal_info = PersonalInfo.objects.filter(is_active=True).first()
        if personal_info:
            portfolio_data['personal_info'] = {
                'name': personal_info.name or '',
                'title': personal_info.title or '',
                'bio': personal_info.bio or '',
                'email': personal_info.email or '',
                'phone': personal_info.phone or '',
                'location': personal_info.location or '',
                'birth_date': getattr(personal_info, 'birth_date', '') or '',
                'linkedin_url': personal_info.linkedin_url or '',
                'github_url': personal_info.github_url or ''
            }
        else:
            # Use defaults if no active personal info
            portfolio_data['personal_info'] = {
                'name': '',
                'title': '',
                'bio': '',
                'email': '',
                'phone': '',
                'location': '',
                'birth_date': '',
                'linkedin_url': '',
                'github_url': ''
            }
        
        # About
        about = About.objects.filter(is_active=True).first()
        if about:
            portfolio_data['about'] = {
                'title': about.title or 'Who am I?',
                'description': about.description or ''
            }
        else:
            portfolio_data['about'] = {
                'title': 'Who am I?',
                'description': ''
            }
        
        # Skills
        skills_data = {
            'technical': [],
            'soft': [],
            'languages': [],
            'tools': []
        }
        
        skills = Skill.objects.filter(is_active=True).order_by('skill_type', 'order', 'name')
        for skill in skills:
            skill_dict = {'name': skill.name}
            
            # Proficiency is deprecated - do not include it in the data
            
            if skill.skill_type == 'technical':
                skills_data['technical'].append(skill_dict)
            elif skill.skill_type == 'soft':
                skills_data['soft'].append(skill_dict)
            elif skill.skill_type == 'language':
                skills_data['languages'].append(skill_dict)
            elif skill.skill_type == 'tool':
                skills_data['tools'].append(skill_dict)
        
        portfolio_data['skills'] = skills_data
        
        # Projects
        projects = Project.objects.filter(is_active=True).order_by('order', '-created_at')
        portfolio_data['projects'] = []
        for project in projects:
            tech_list = []
            if project.technologies:
                tech_list = [tech.strip() for tech in project.technologies.split(',') if tech.strip()]
            portfolio_data['projects'].append({
                'title': project.title or '',
                'description': project.description or '',
                'technologies': tech_list
            })
        
        # Experience
        experiences = Experience.objects.filter(is_active=True).order_by('order', '-created_at')
        portfolio_data['experience'] = []
        for exp in experiences:
            portfolio_data['experience'].append({
                'title': exp.title or '',
                'company': exp.company or '',
                'period': exp.period or ''
            })
        
        # Education
        educations = Education.objects.filter(is_active=True).order_by('order', '-created_at')
        portfolio_data['education'] = []
        for edu in educations:
            portfolio_data['education'].append({
                'degree': edu.degree or '',
                'institution': edu.institution or '',
                'period': edu.period or ''
            })
        
        # Interests
        interests = Interest.objects.filter(is_active=True).order_by('category', 'order', 'title')
        portfolio_data['interests'] = []
        for interest in interests:
            portfolio_data['interests'].append({
                'title': interest.title or '',
                'category': interest.category or 'other',
                'description': interest.description or ''
            })
        
        # Daily Routine - Note: This is hardcoded in agent.py, not in database
        # We'll keep the existing daily_routine from the file if it exists
        # For now, we'll leave it empty and let the user manually update it
        # Or we can add a model for it later
        portfolio_data['daily_routine'] = {
            'weekday': {
                'schedule': []
            },
            'weekend': {
                'schedule': []
            }
        }
        
        return portfolio_data

