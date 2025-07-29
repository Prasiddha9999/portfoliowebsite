import os
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, Http404
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.views.static import serve
import json
from .models import (
    Contact, Education, Experience, Project, About, DailyHoroscope,
    PersonalInfo, Skill, Service, SiteConfiguration, Expertise
)
from .nepali_date_converter import NepaliDateConverter

@csrf_exempt
def index(request):
    """
    View for the home page
    """
    print("Request method:", request.method)
    if request.method == 'POST':
        print("POST data:", request.POST)
        if 'contact_form' in request.POST:
            print("Processing contact form")
            name = request.POST.get('name')
            email = request.POST.get('email')
            subject = request.POST.get('subject')
            message = request.POST.get('message')

            print(f"Form data: {name}, {email}, {subject}, {message}")

            # Save to database
            try:
                contact = Contact(
                    name=name,
                    email=email,
                    subject=subject,
                    message=message
                )
                contact.save()
                print("Contact saved successfully!")

                # Store contact info in session for thank you page
                request.session['contact_name'] = name
                request.session['contact_email'] = email
                request.session['contact_subject'] = subject

                # Redirect to thank you page
                return redirect('thank_you')
            except Exception as e:
                print("Error saving contact:", str(e))
                messages.error(request, f'Error: {str(e)}')
                return redirect('index')

        elif 'date_converter' in request.POST:
            date_str = request.POST.get('date')
            conversion_type = request.POST.get('conversion_type')

            try:
                # Initialize the accurate Nepali date converter
                converter = NepaliDateConverter()

                if conversion_type == 'en_to_np':
                    # Convert English AD to Nepali BS
                    converted_date = converter.convert_date(date_str, 'ad_to_bs')
                    original_format = "English (AD)"
                    converted_format = "Nepali (BS)"
                else:
                    # Convert Nepali BS to English AD
                    converted_date = converter.convert_date(date_str, 'bs_to_ad')
                    original_format = "Nepali (BS)"
                    converted_format = "English (AD)"

                # Store conversion result in session for overlay display
                request.session['conversion_result'] = {
                    'original_date': date_str,
                    'converted_date': converted_date,
                    'original_format': original_format,
                    'converted_format': converted_format,
                    'show_overlay': True  # Flag to show the overlay
                }

                # Set session modified flag to ensure changes are saved
                request.session.modified = True
            except Exception as e:
                messages.error(request, f'Error converting date: {str(e)}')

            return redirect('index')

    # Get all dynamic data for the homepage
    personal_info = PersonalInfo.objects.filter(is_active=True).first()
    site_config = SiteConfiguration.objects.filter(is_active=True).first()
    about_section = About.objects.filter(is_active=True).first()

    # Get skills by category
    technical_skills = Skill.objects.filter(is_active=True, skill_type='technical')
    soft_skills = Skill.objects.filter(is_active=True, skill_type='soft')
    languages = Skill.objects.filter(is_active=True, skill_type='language')
    tools = Skill.objects.filter(is_active=True, skill_type='tool')

    # Get expertise for typing animation
    expertise = Expertise.objects.filter(is_active=True)

    # Get projects
    projects = Project.objects.filter(is_active=True).order_by('order', '-created_at')
    featured_projects = Project.objects.filter(is_active=True, is_featured=True)[:3]

    context = {
        # Dynamic personal information
        'personal_info': personal_info,
        'site_config': site_config,
        'about_section': about_section,

        # Skills organized by category
        'technical_skills': technical_skills,
        'soft_skills': soft_skills,
        'languages': languages,
        'tools': tools,

        # Expertise for typing animation
        'expertise': expertise,

        # Projects and other content
        'projects': projects,
        'featured_projects': featured_projects,
        'experience': Experience.objects.filter(is_active=True).order_by('order', '-created_at'),
        'education': Education.objects.filter(is_active=True).order_by('order', '-created_at'),

        # Fallback data if no PersonalInfo exists
        'name': personal_info.name if personal_info else 'Your Name',
        'title': personal_info.title if personal_info else 'Your Title',
        'email': personal_info.email if personal_info else 'your@email.com',
        'phone': personal_info.phone if personal_info else '+977-XXXXXXXXX',
        'location': personal_info.location if personal_info else 'Your Location',
        'github': personal_info.github_url if personal_info else '#',
        'linkedin': personal_info.linkedin_url if personal_info else '#',
    }
    return render(request, 'main/index.html', context)

def services(request):
    # Get dynamic data for services page
    personal_info = PersonalInfo.objects.filter(is_active=True).first()
    site_config = SiteConfiguration.objects.filter(is_active=True).first()
    manual_services = Service.objects.filter(is_active=True)

    context = {
        'personal_info': personal_info,
        'site_config': site_config,
        'manual_services': manual_services,
        'name': personal_info.name if personal_info else 'Your Name',
    }

    # Handle date converter form submission
    if request.method == 'POST' and 'date_converter' in request.POST:
        date_str = request.POST.get('date')
        conversion_type = request.POST.get('conversion_type')

        try:
            # Initialize the accurate Nepali date converter
            converter = NepaliDateConverter()

            if conversion_type == 'en_to_np':
                # Convert English AD to Nepali BS
                converted_date = converter.convert_date(date_str, 'ad_to_bs')
                original_format = "English (AD)"
                converted_format = "Nepali (BS)"
            else:
                # Convert Nepali BS to English AD
                converted_date = converter.convert_date(date_str, 'bs_to_ad')
                original_format = "Nepali (BS)"
                converted_format = "English (AD)"

            context.update({
                'converted_date': converted_date,
                'date_input': date_str,
                'original_format': original_format,
                'converted_format': converted_format,
            })

        except ValueError as e:
            context['error_message'] = str(e)

    return render(request, 'main/services.html', context)

def thank_you(request):
    """
    View for the thank you page after contact form submission
    """
    context = {
        'name': 'Prasiddha Regmi',
        'contact_name': request.session.get('contact_name', ''),
        'contact_email': request.session.get('contact_email', ''),
        'contact_subject': request.session.get('contact_subject', '')
    }
    return render(request, 'main/thank_you.html', context)

def horoscope_api(request, sign):
    """API endpoint to get daily horoscope for a zodiac sign"""
    try:
        today = timezone.now().date()

        # Try to get today's horoscope for the sign
        horoscope = DailyHoroscope.objects.filter(
            zodiac_sign=sign.lower(),
            date=today,
            is_active=True
        ).first()

        if not horoscope:
            # If no horoscope for today, get the most recent one
            horoscope = DailyHoroscope.objects.filter(
                zodiac_sign=sign.lower(),
                is_active=True
            ).order_by('-date').first()

        if horoscope:
            # Return horoscope data in the expected format
            data = {
                'current_date': horoscope.date.strftime('%B %d, %Y'),
                'compatibility': horoscope.compatibility or '',
                'lucky_time': horoscope.lucky_time,
                'lucky_number': horoscope.lucky_number,
                'color': horoscope.lucky_color,
                'date_range': horoscope.get_date_range(),
                'mood': horoscope.mood,
                'description': horoscope.description
            }
            return JsonResponse(data)
        else:
            # Return fallback data if no horoscope found
            fallback_data = {
                'current_date': today.strftime('%B %d, %Y'),
                'compatibility': 'Cancer',
                'lucky_time': '9am',
                'lucky_number': 7,
                'color': 'Blue',
                'date_range': get_zodiac_date_range(sign.lower()),
                'mood': 'Positive',
                'description': 'The stars suggest that today brings new opportunities for growth and success. Stay positive and trust your instincts. Good things are coming your way!'
            }
            return JsonResponse(fallback_data)

    except Exception as e:
        # Return error response
        return JsonResponse({
            'error': 'Failed to fetch horoscope',
            'message': str(e)
        }, status=500)

def get_zodiac_date_range(sign):
    """Helper function to get date range for zodiac signs"""
    date_ranges = {
        'aries': 'Mar 21 - Apr 20',
        'taurus': 'Apr 21 - May 21',
        'gemini': 'May 22 - Jun 21',
        'cancer': 'Jun 22 - Jul 22',
        'leo': 'Jul 23 - Aug 23',
        'virgo': 'Aug 24 - Sep 23',
        'libra': 'Sep 24 - Oct 23',
        'scorpio': 'Oct 24 - Nov 22',
        'sagittarius': 'Nov 23 - Dec 21',
        'capricorn': 'Dec 22 - Jan 20',
        'aquarius': 'Jan 21 - Feb 19',
        'pisces': 'Feb 20 - Mar 20',
    }
    return date_ranges.get(sign, '')

@csrf_exempt
@require_http_methods(["POST"])
def convert_date_api(request):
    """API endpoint for date conversion"""
    try:
        data = json.loads(request.body)
        date_str = data.get('date')
        conversion_type = data.get('conversion_type')

        if not date_str or not conversion_type:
            return JsonResponse({
                'success': False,
                'error': 'Date and conversion type are required'
            }, status=400)

        # Initialize the converter
        converter = NepaliDateConverter()

        try:
            # Parse the date string
            year, month, day = map(int, date_str.split('-'))

            if conversion_type == 'ad_to_bs':
                # Convert AD to BS
                converted_date = converter.ad_to_bs(year, month, day)
                result = {
                    'success': True,
                    'original_date': date_str,
                    'original_format': 'AD',
                    'converted_date': converted_date,
                    'converted_format': 'BS'
                }
            elif conversion_type == 'bs_to_ad':
                # Convert BS to AD
                converted_date = converter.bs_to_ad(year, month, day)
                result = {
                    'success': True,
                    'original_date': date_str,
                    'original_format': 'BS',
                    'converted_date': converted_date,
                    'converted_format': 'AD'
                }
            else:
                return JsonResponse({
                    'success': False,
                    'error': 'Invalid conversion type'
                }, status=400)

            return JsonResponse(result)

        except ValueError as e:
            # If conversion fails, return error
            return JsonResponse({
                'success': False,
                'error': f'Date conversion failed: {str(e)}',
                'original_date': date_str,
                'original_format': 'AD' if conversion_type == 'ad_to_bs' else 'BS'
            })

    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=500)


# Custom static file serving views for production hosting
def serve_static(request, path):
    """
    Custom static file serving for production hosting environments
    """
    # Try serving from STATIC_ROOT first
    static_root_path = os.path.join(settings.STATIC_ROOT, path)
    if os.path.exists(static_root_path):
        return serve(request, path, document_root=settings.STATIC_ROOT)

    # Fallback to STATICFILES_DIRS
    if hasattr(settings, 'STATICFILES_DIRS') and settings.STATICFILES_DIRS:
        for static_dir in settings.STATICFILES_DIRS:
            static_dir_path = os.path.join(static_dir, path)
            if os.path.exists(static_dir_path):
                return serve(request, path, document_root=static_dir)

    # File not found
    raise Http404("Static file not found")


def serve_media(request, path):
    """
    Custom media file serving for production hosting environments
    """
    return serve(request, path, document_root=settings.MEDIA_ROOT)
