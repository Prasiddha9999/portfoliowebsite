from django import template
from main.models import PersonalInfo, SiteConfiguration, Expertise

register = template.Library()

@register.inclusion_tag('main/partials/dynamic_meta.html')
def dynamic_meta():
    """Include dynamic meta tags"""
    site_config = SiteConfiguration.objects.filter(is_active=True).first()
    personal_info = PersonalInfo.objects.filter(is_active=True).first()
    
    return {
        'site_config': site_config,
        'personal_info': personal_info,
    }

@register.simple_tag
def get_site_config():
    """Get active site configuration"""
    return SiteConfiguration.objects.filter(is_active=True).first()

@register.simple_tag
def get_personal_info():
    """Get active personal information"""
    return PersonalInfo.objects.filter(is_active=True).first()

@register.simple_tag
def get_expertise():
    """Get active expertise for typing animation"""
    return Expertise.objects.filter(is_active=True)

@register.filter
def get_skill_icon(skill_type):
    """Get default icon for skill type"""
    icons = {
        'technical': 'fas fa-code',
        'soft': 'fas fa-users',
        'language': 'fas fa-language',
        'tool': 'fas fa-tools',
    }
    return icons.get(skill_type, 'fas fa-star')

@register.filter
def skill_color(skill_type):
    """Get color class for skill type"""
    colors = {
        'technical': 'primary',
        'soft': 'success',
        'language': 'info',
        'tool': 'warning',
    }
    return colors.get(skill_type, 'secondary')


@register.filter
def headline(text, length=80):
    """First line of a post, used as its title."""
    first = (text or "").strip().splitlines()[0].strip() if (text or "").strip() else "Update"
    return first if len(first) <= length else first[: length - 1].rstrip() + "…"


@register.filter
def excerpt(text):
    """Post body without its first line, for list previews."""
    lines = (text or "").strip().splitlines()
    return " ".join(l.strip() for l in lines[1:] if l.strip())


@register.filter
def body_text(text):
    """Post body after its first line (the headline), keeping line breaks."""
    lines = (text or "").strip().splitlines()
    return "\n".join(lines[1:]).strip()
