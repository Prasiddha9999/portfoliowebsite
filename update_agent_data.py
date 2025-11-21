"""
Script to update portfolio data in agent.py from database
This is called automatically when the server starts
"""
import os
import sys
import json
import re
from pathlib import Path

def update_agent_data():
    """Update PORTFOLIO_DATA in agent.py from database"""
    try:
        # Only setup Django if not already configured
        if 'django' not in sys.modules or not hasattr(sys.modules.get('django'), 'apps'):
            import django
            os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Portfolio.settings')
            django.setup()
        
        from main.models import PersonalInfo, About, Skill, Project, Experience, Education, Interest
        # Get all portfolio data
        personal_info = PersonalInfo.objects.filter(is_active=True).first()
        about_section = About.objects.filter(is_active=True).first()

        technical_skills = Skill.objects.filter(is_active=True, skill_type='technical')
        soft_skills = Skill.objects.filter(is_active=True, skill_type='soft')
        languages = Skill.objects.filter(is_active=True, skill_type='language')
        tools = Skill.objects.filter(is_active=True, skill_type='tool')

        projects = Project.objects.filter(is_active=True).order_by('order', '-created_at')
        experience = Experience.objects.filter(is_active=True).order_by('order', '-created_at')
        education = Education.objects.filter(is_active=True).order_by('order', '-created_at')
        interests = Interest.objects.filter(is_active=True).order_by('category', 'order', 'title')

        # Build portfolio data
        portfolio_data = {
            "personal_info": {
                "name": personal_info.name if personal_info else "Prasiddha Regmi",
                "title": personal_info.title if personal_info else "",
                "bio": personal_info.bio if personal_info else "",
                "email": personal_info.email if personal_info else "regmisailesh9999@gmail.com",
                "phone": personal_info.phone if personal_info else "",
                "location": personal_info.location if personal_info else "",
                "birth_date": "September 25, 2001",  # Hardcoded birth date
                "linkedin_url": personal_info.linkedin_url if personal_info else "",
                "github_url": personal_info.github_url if personal_info else "",
            },
            "about": {
                "title": about_section.title if about_section else "",
                "description": about_section.description if about_section else "",
            },
            "skills": {
                "technical": [{"name": s.name, "proficiency": s.proficiency} for s in technical_skills],
                "soft": [{"name": s.name} for s in soft_skills],
                "languages": [{"name": s.name} for s in languages],
                "tools": [{"name": s.name} for s in tools],
            },
            "projects": [{
                "title": p.title,
                "description": p.description,
                "technologies": p.get_technologies_list(),
            } for p in projects],
            "experience": [{
                "title": e.title,
                "company": e.company,
                "period": e.period,
            } for e in experience],
            "education": [{
                "degree": e.degree,
                "institution": e.institution,
                "period": e.period,
            } for e in education],
            "interests": [{
                "title": i.title,
                "category": i.category,
                "description": i.description if i.description else "",
            } for i in interests],
        }

        # Get the base directory (project root)
        base_dir = Path(__file__).resolve().parent
        agent_file = base_dir / 'myportfolioagent' / 'agent.py'
        
        # Read agent.py
        with open(agent_file, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.splitlines(True)  # Keep line endings
        
        # Try to preserve daily_routine from existing file
        try:
            # Extract existing daily_routine if it exists
            import re
            daily_routine_match = re.search(r'"daily_routine"\s*:\s*\{[^}]*(?:\{[^}]*\}[^}]*)*\}', content, re.DOTALL)
            if daily_routine_match:
                # Try to parse it as JSON
                daily_routine_str = daily_routine_match.group(0)
                # Extract just the daily_routine part
                daily_routine_start = content.find('"daily_routine"')
                if daily_routine_start != -1:
                    # Find the matching closing brace for daily_routine
                    brace_count = 0
                    daily_routine_end = daily_routine_start
                    in_daily_routine = False
                    for i in range(daily_routine_start, len(content)):
                        if content[i] == '{':
                            brace_count += 1
                            in_daily_routine = True
                        elif content[i] == '}':
                            brace_count -= 1
                            if in_daily_routine and brace_count == 0:
                                daily_routine_end = i + 1
                                break
                    # Try to parse the daily_routine JSON
                    try:
                        daily_routine_json = content[daily_routine_start:daily_routine_end]
                        # Extract just the value part
                        if ':' in daily_routine_json:
                            daily_routine_value = daily_routine_json.split(':', 1)[1].strip().rstrip(',')
                            existing_daily_routine = json.loads(daily_routine_value)
                            portfolio_data['daily_routine'] = existing_daily_routine
                            print("Preserved existing daily_routine from agent.py")
                    except:
                        pass  # If parsing fails, just continue without it
        except:
            pass  # If extraction fails, continue without preserving

        # Convert to Python dict format with proper formatting
        data_python = json.dumps(portfolio_data, indent=4, ensure_ascii=False)
        
        # Find the line with PORTFOLIO_DATA = {
        start_line_idx = None
        for i, line in enumerate(lines):
            if 'PORTFOLIO_DATA = {' in line:
                start_line_idx = i
                break
        
        if start_line_idx is None:
            print("Could not find PORTFOLIO_DATA in agent.py")
            return False
        
        # Find the matching closing brace by counting braces
        brace_count = 0
        end_line_idx = start_line_idx
        
        for i in range(start_line_idx, len(lines)):
            line = lines[i]
            # Count braces in this line
            for char in line:
                if char == '{':
                    brace_count += 1
                elif char == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end_line_idx = i
                        break
            if brace_count == 0:
                break
        
        # Reconstruct the file
        # Keep everything before PORTFOLIO_DATA
        new_lines = lines[:start_line_idx]
        
        # Add the new PORTFOLIO_DATA
        new_lines.append(f'PORTFOLIO_DATA = {data_python}\n')
        
        # Skip the old PORTFOLIO_DATA lines and add everything after
        new_lines.extend(lines[end_line_idx + 1:])
        
        new_content = ''.join(new_lines)

        # Write back
        with open(agent_file, 'w', encoding='utf-8') as f:
            f.write(new_content)

        print("Portfolio data updated in agent.py from database")
        return True
    except Exception as e:
        import traceback
        print(f"Error updating agent data: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    update_agent_data()

