
import os
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse, Http404
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.views.static import serve
import json
import re
from urllib.parse import quote
from datetime import datetime
from .models import (
    Contact, Education, Experience, Project, About, DailyHoroscope,
    PersonalInfo, Skill, Service, SiteConfiguration, Expertise, ChatConfiguration, Interest,
    Post, PostComment, PostLike
)
from .nepali_date_converter import NepaliDateConverter
from site_secrets.store import get_secret

@csrf_exempt
def index(request):
    """
    View for the home page
    """
    if request.method == 'POST':
        if 'contact_form' in request.POST:
            name = request.POST.get('name')
            email = request.POST.get('email')
            subject = request.POST.get('subject')
            message = request.POST.get('message')


            # Save to database
            try:
                contact = Contact(
                    name=name,
                    email=email,
                    subject=subject,
                    message=message
                )
                contact.save()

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

    # Get chat configuration
    chat_config = ChatConfiguration.objects.filter(is_active=True).first()

    # Get interests/hobbies
    interests = Interest.objects.filter(is_active=True).order_by('category', 'order', 'title')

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

        # Chat configuration
        'chat_config': chat_config,

        # Interests/Hobbies
        'interests': interests,

        # Fallback data if no PersonalInfo exists
        'name': personal_info.name if personal_info else 'Your Name',
        'title': personal_info.title if personal_info else 'Your Title',
        'email': personal_info.email if personal_info else 'your@email.com',
        'phone': personal_info.phone if personal_info else '+977-XXXXXXXXX',
        'location': personal_info.location if personal_info else 'Your Location',
        'github': personal_info.github_url if personal_info else '#',
        'linkedin': personal_info.linkedin_url if personal_info else '#',
    }
    unique_tech = _unique_skills(technical_skills)
    context.update({
        'skill_groups': _group_skills(unique_tech),
        'tools': _unique_skills(tools),
        'home_projects': projects[:6],
        'project_count': projects.count(),
        'location_link': f"https://www.google.com/maps/search/?api=1&query={quote(context['location'])}",
        'seo': {'title': f"{context['name']} · {context['title']}"},
    })
    return render(request, 'main/index.html', context)


SKILL_GROUPS = [
    ("Languages", {"python", "javascript", "typescript", "c", "c++", "java", "c#", "sql", "html", "css"}),
    ("Backend & APIs", {"django", "django framework", "express.js", "node.js", "fastapi", "flask", "rest api", "rest apis"}),
    ("Data, AI & automation", {"ai", "ml", "dl", "data science", "n8n", "pyspark", "spark", "pandas"}),
    ("Cloud & data stores", {"aws", "azure", "gcp", "nosql", "mongodb", "postgresql", "mysql", "redis"}),
]


def _unique_skills(skills):
    seen, out = set(), []
    for skill in skills:
        key = skill.name.strip().lower()
        if key not in seen:
            seen.add(key)
            out.append(skill)
    return out


def _group_skills(skills):
    groups = {label: [] for label, _ in SKILL_GROUPS}
    other = []
    for skill in skills:
        key = skill.name.strip().lower()
        label = next((label for label, keys in SKILL_GROUPS if key in keys), None)
        (groups[label] if label else other).append(skill)
    result = [(label, items) for label, items in groups.items() if items]
    if other:
        result.append(("More", other))
    return result


def projects_page(request):
    projects = Project.objects.filter(is_active=True).order_by('order', '-created_at')
    by_key = {}
    for p in projects:
        if p.category and p.category.strip():
            by_key.setdefault(p.category.strip().lower(), p.category.strip())
    categories = sorted(by_key.values(), key=str.lower)
    return render(request, 'main/projects.html', {
        'projects': projects,
        'categories': categories,
        'seo': {'title': 'Work · Prasiddha Regmi', 'description': 'Selected software, data and AI projects: live products, research prototypes and embedded systems.'},
    })


def post_detail(request, post_id):
    post = get_object_or_404(Post, pk=post_id, is_active=True)
    comments = post.comments.filter(is_approved=True).order_by('created_at')
    more = Post.objects.filter(is_active=True).exclude(pk=post.pk).order_by('-created_at')[:3]
    first_line = (post.content or '').strip().splitlines()[0] if (post.content or '').strip() else 'Update'
    return render(request, 'main/post_detail.html', {
        'post': post,
        'comments': comments,
        'more_posts': more,
        'seo': {
            'title': f"{first_line[:60]} · Updates",
            'description': (post.content or '')[:155],
            'image': request.build_absolute_uri(post.image.url) if post.image else None,
            'type': 'article',
        },
    })


def robots_txt(request):
    from django.http import HttpResponse
    body = "User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\nDisallow: /test-form/\n"
    body += f"Sitemap: {request.build_absolute_uri('/sitemap.xml')}\n"
    return HttpResponse(body, content_type="text/plain")


def sitemap_xml(request):
    from django.http import HttpResponse
    from django.urls import reverse
    urls = [reverse('index'), reverse('projects'), reverse('updates'), reverse('services')]
    urls += [reverse('post_detail', args=[p.pk]) for p in Post.objects.filter(is_active=True)]
    items = "".join(f"<url><loc>{request.build_absolute_uri(u)}</loc></url>" for u in urls)
    xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{items}</urlset>'
    return HttpResponse(xml, content_type="application/xml")

def updates(request):
    """View for the social feed/updates page"""
    # Get all dynamic data
    personal_info = PersonalInfo.objects.filter(is_active=True).first()
    site_config = SiteConfiguration.objects.filter(is_active=True).first()
    chat_config = ChatConfiguration.objects.filter(is_active=True).first()
    
    # Get posts for social feed
    posts = Post.objects.filter(is_active=True).order_by('-created_at')
    
    context = {
        'personal_info': personal_info,
        'site_config': site_config,
        'chat_config': chat_config,
        'posts': posts,
        'name': personal_info.name if personal_info else 'Your Name',
    }
    context['seo'] = {'title': 'Updates · Prasiddha Regmi', 'description': 'Short notes, milestones and moments from my work and life.'}
    return render(request, 'main/updates.html', context)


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

    context['seo'] = {'title': 'Tools · Prasiddha Regmi', 'description': 'Free mini tools: Nepali date converter (BS/AD), live weather, daily horoscope (Rasifal) and a love calculator.'}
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
    from datetime import date
    from .models import DailyHoroscope
    
    try:
        # Normalize the sign to lowercase
        sign = sign.lower().strip()
        
        # First, try to get from database
        today = date.today()
        try:
            horoscope = DailyHoroscope.objects.filter(
                zodiac_sign=sign,
                date=today,
                is_active=True
            ).first()
            
            if horoscope:
                return JsonResponse({
                    'current_date': horoscope.date.strftime('%B %d, %Y'),
                    'compatibility': horoscope.compatibility or '',
                    'lucky_time': horoscope.lucky_time,
                    'lucky_number': horoscope.lucky_number,
                    'color': horoscope.lucky_color,
                    'mood': horoscope.mood,
                    'description': horoscope.description,
                    'source': 'Database',
                    'date_range': horoscope.get_date_range()
                })
        except Exception as db_error:
            print(f"Database error: {db_error}")
        
        # If not in database, try to get from scraping
        result = get_horoscope_by_sign(sign)
        
        if result['success'] and result.get('data'):
            data = result['data']
            # Verify the sign matches (double check)
            if data.get('sign', '').lower() == sign.lower():
                return JsonResponse({
                    'current_date': timezone.now().strftime('%B %d, %Y'),
                    'compatibility': data.get('compatibility', ''),
                    'lucky_time': data.get('lucky_time', ''),
                    'lucky_number': data.get('lucky_number', ''),
                    'color': data.get('lucky_color', ''),
                    'mood': data.get('mood', ''),
                    'description': data.get('description', ''),
                    'source': 'Hamro Patro',
                    'scraped_at': data.get('scraped_at', ''),
                    'date_range': get_zodiac_date_range(sign)
                })
            else:
                # Sign mismatch - return error
                return JsonResponse({
                    'error': f'Sign mismatch: requested {sign}, got {data.get("sign", "unknown")}',
                    'message': 'Failed to fetch correct horoscope'
                }, status=500)
        else:
            # Return error response
            return JsonResponse({
                'error': result.get('error', 'Failed to fetch horoscope'),
                'message': 'Web scraping failed'
            }, status=500)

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


def scrape_hamro_patro_horoscope():
    """Scrape horoscope data from Hamro Patro website"""
    import requests
    from bs4 import BeautifulSoup
    from datetime import datetime
    import time
    import random
    
    base_url = "https://www.hamropatro.com"
    horoscopes = []
    
    # Zodiac signs mapping
    zodiac_mapping = {
        'aries': 'mesh',
        'taurus': 'brish',
        'gemini': 'mithun',
        'cancer': 'karkat',
        'leo': 'sinha',
        'virgo': 'kanya',
        'libra': 'tula',
        'scorpio': 'brishchik',
        'sagittarius': 'dhanu',
        'capricorn': 'makar',
        'aquarius': 'kumbha',
        'pisces': 'meen'
    }
    
    try:
        for english_sign, nepali_sign in zodiac_mapping.items():
            try:
                # Construct URL for each zodiac sign
                url = f"{base_url}/rashifal/{nepali_sign}"
                
                # Add headers to mimic browser request
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Accept-Encoding': 'gzip, deflate',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                }
                
                response = requests.get(url, headers=headers, timeout=10)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Extract horoscope data
                horoscope_data = {
                    'sign': english_sign,
                    'nepali_sign': nepali_sign,
                    'description': '',
                    'lucky_number': '',
                    'lucky_color': '',
                    'lucky_time': '',
                    'mood': '',
                    'compatibility': '',
                    'image': '',
                    'link': url,
                    'scraped_at': datetime.now().isoformat()
                }
                
                # Try to find horoscope description
                description_selectors = [
                    '.rashifal-content p',
                    '.horoscope-content p',
                    '.content p',
                    'p[class*="rashifal"]',
                    'p[class*="horoscope"]'
                ]
                
                # Try to find horoscope image
                image_selectors = [
                    '.rashifal-content img',
                    '.horoscope-content img',
                    '.content img',
                    'img[class*="rashifal"]',
                    'img[class*="horoscope"]',
                    '.main-content img',
                    'img[src*="rashifal"]',
                    'img[src*="horoscope"]'
                ]
                
                # Extract image if found
                for img_selector in image_selectors:
                    img_elements = soup.select(img_selector)
                    if img_elements:
                        for img in img_elements:
                            img_src = img.get('src')
                            if img_src:
                                # Convert relative URL to absolute
                                if img_src.startswith('/'):
                                    img_src = f"{base_url}{img_src}"
                                elif not img_src.startswith('http'):
                                    img_src = f"{base_url}/{img_src}"
                                horoscope_data['image'] = img_src
                                break
                        if horoscope_data['image']:
                            break
                
                for selector in description_selectors:
                    desc_elements = soup.select(selector)
                    if desc_elements:
                        # Get the first meaningful paragraph
                        for element in desc_elements:
                            text = element.get_text(strip=True)
                            if len(text) > 50:  # Meaningful content
                                horoscope_data['description'] = text
                                break
                        if horoscope_data['description']:
                            break
                
                # If no description found, try alternative selectors
                if not horoscope_data['description']:
                    # Look for any text content that might be horoscope
                    text_content = soup.get_text()
                    lines = [line.strip() for line in text_content.split('\n') if line.strip()]
                    
                    for line in lines:
                        if len(line) > 100 and any(word in line.lower() for word in ['आज', 'आपको', 'आप', 'दिन', 'समय']):
                            horoscope_data['description'] = line[:500]  # Limit length
                            break
                
                # Generate fallback data if scraping fails
                if not horoscope_data['description']:
                    horoscope_data['description'] = f"Today is auspicious for {english_sign} sign. Your day will be filled with positive energy."
                
                # Add fallback image if no image found
                if not horoscope_data['image']:
                    # Use placeholder images for each zodiac sign
                    zodiac_images = {
                        'aries': 'https://via.placeholder.com/120x120/ff6b6b/ffffff?text=♈',
                        'taurus': 'https://via.placeholder.com/120x120/4ecdc4/ffffff?text=♉',
                        'gemini': 'https://via.placeholder.com/120x120/45b7d1/ffffff?text=♊',
                        'cancer': 'https://via.placeholder.com/120x120/96ceb4/ffffff?text=♋',
                        'leo': 'https://via.placeholder.com/120x120/feca57/ffffff?text=♌',
                        'virgo': 'https://via.placeholder.com/120x120/ff9ff3/ffffff?text=♍',
                        'libra': 'https://via.placeholder.com/120x120/54a0ff/ffffff?text=♎',
                        'scorpio': 'https://via.placeholder.com/120x120/5f27cd/ffffff?text=♏',
                        'sagittarius': 'https://via.placeholder.com/120x120/00d2d3/ffffff?text=♐',
                        'capricorn': 'https://via.placeholder.com/120x120/ff9f43/ffffff?text=♑',
                        'aquarius': 'https://via.placeholder.com/120x120/10ac84/ffffff?text=♒',
                        'pisces': 'https://via.placeholder.com/120x120/5f27cd/ffffff?text=♓'
                    }
                    horoscope_data['image'] = zodiac_images.get(english_sign.lower(), 'https://via.placeholder.com/120x120/17a2b8/ffffff?text=⭐')
                
                # Generate random lucky elements (LEARNING PURPOSE ONLY - NOT FROM HAMRO PATRO)
                lucky_numbers = [1, 3, 7, 9, 11, 13, 17, 21, 25, 33, 37, 41, 45, 49, 51, 55, 59, 63, 67, 71, 75, 79, 83, 87, 91, 95, 99]
                lucky_colors = ['Red', 'Blue', 'Green', 'Yellow', 'White', 'Black', 'Pink', 'Orange', 'Purple', 'Brown']
                lucky_times = ['6:00 AM', '9:00 AM', '12:00 PM', '3:00 PM', '6:00 PM', '9:00 PM']
                moods = ['Positive', 'Excited', 'Calm', 'Confident', 'Happy', 'Optimistic']
                compatibilities = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
                
                horoscope_data['lucky_number'] = random.choice(lucky_numbers)
                horoscope_data['lucky_color'] = random.choice(lucky_colors)
                horoscope_data['lucky_time'] = random.choice(lucky_times)
                horoscope_data['mood'] = random.choice(moods)
                horoscope_data['compatibility'] = random.choice(compatibilities)
                
                horoscopes.append(horoscope_data)
                
                # Add delay to be respectful to the server
                time.sleep(1)
                
            except Exception as e:
                print(f"Error scraping {english_sign}: {str(e)}")
                # Add fallback data for failed scraping (LEARNING PURPOSE ONLY)
                zodiac_images = {
                    'aries': 'https://via.placeholder.com/120x120/ff6b6b/ffffff?text=♈',
                    'taurus': 'https://via.placeholder.com/120x120/4ecdc4/ffffff?text=♉',
                    'gemini': 'https://via.placeholder.com/120x120/45b7d1/ffffff?text=♊',
                    'cancer': 'https://via.placeholder.com/120x120/96ceb4/ffffff?text=♋',
                    'leo': 'https://via.placeholder.com/120x120/feca57/ffffff?text=♌',
                    'virgo': 'https://via.placeholder.com/120x120/ff9ff3/ffffff?text=♍',
                    'libra': 'https://via.placeholder.com/120x120/54a0ff/ffffff?text=♎',
                    'scorpio': 'https://via.placeholder.com/120x120/5f27cd/ffffff?text=♏',
                    'sagittarius': 'https://via.placeholder.com/120x120/00d2d3/ffffff?text=♐',
                    'capricorn': 'https://via.placeholder.com/120x120/ff9f43/ffffff?text=♑',
                    'aquarius': 'https://via.placeholder.com/120x120/10ac84/ffffff?text=♒',
                    'pisces': 'https://via.placeholder.com/120x120/5f27cd/ffffff?text=♓'
                }
                
                fallback_data = {
                    'sign': english_sign,
                    'nepali_sign': nepali_sign,
                    'description': f"Today is auspicious for {english_sign} sign. Your day will be filled with positive energy.",
                    'lucky_number': random.randint(1, 99),
                    'lucky_color': 'Blue',
                    'lucky_time': '9:00 AM',
                    'mood': 'Positive',
                    'compatibility': 'Aries',
                    'image': zodiac_images.get(english_sign.lower(), 'https://via.placeholder.com/120x120/17a2b8/ffffff?text=⭐'),
                    'link': f"{base_url}/rashifal/{nepali_sign}",
                    'scraped_at': datetime.now().isoformat()
                }
                horoscopes.append(fallback_data)
        
        return {
            'success': True,
            'data': horoscopes,
            'source': 'Hamro Patro',
            'scraped_at': datetime.now().isoformat(),
            'total_horoscopes': len(horoscopes)
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'data': [],
            'source': 'Hamro Patro',
            'scraped_at': datetime.now().isoformat()
        }


def get_horoscope_by_sign(sign):
    """Get horoscope for a specific zodiac sign"""
    import requests
    import re
    import json as _json
    from datetime import datetime
    import random

    try:
        sign = sign.lower().strip()

        # English -> Hamro Patro slug (slugs changed: sinha->singha, brishchik->brischik)
        zodiac_mapping = {
            'aries': {'nepali': 'मेष', 'nepali_slug': 'mesh'},
            'taurus': {'nepali': 'वृषभ', 'nepali_slug': 'brish'},
            'gemini': {'nepali': 'मिथुन', 'nepali_slug': 'mithun'},
            'cancer': {'nepali': 'कर्कट', 'nepali_slug': 'karkat'},
            'leo': {'nepali': 'सिंह', 'nepali_slug': 'singha'},
            'virgo': {'nepali': 'कन्या', 'nepali_slug': 'kanya'},
            'libra': {'nepali': 'तुला', 'nepali_slug': 'tula'},
            'scorpio': {'nepali': 'वृश्चिक', 'nepali_slug': 'brischik'},
            'sagittarius': {'nepali': 'धनु', 'nepali_slug': 'dhanu'},
            'capricorn': {'nepali': 'मकर', 'nepali_slug': 'makar'},
            'aquarius': {'nepali': 'कुम्भ', 'nepali_slug': 'kumbha'},
            'pisces': {'nepali': 'मीन', 'nepali_slug': 'meen'},
        }

        if sign not in zodiac_mapping:
            return {
                'success': False,
                'error': f'Invalid zodiac sign: {sign}',
                'data': None,
                'source': 'Hamro Patro',
                'scraped_at': datetime.now().isoformat()
            }

        sign_info = zodiac_mapping[sign]
        nepali_name = sign_info['nepali']
        target_slug = sign_info['nepali_slug']
        base_url = "https://www.hamropatro.com"
        url = f"{base_url}/rashifal"

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9,ne;q=0.8',
        }

        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()

        horoscope_data = {
            'sign': sign,
            'nepali_sign': nepali_name,
            'description': '',
            'lucky_number': '',
            'lucky_color': '',
            'lucky_time': '',
            'mood': '',
            'compatibility': '',
            'image': '',
            'link': url,
            'scraped_at': datetime.now().isoformat()
        }

        # The page is client-rendered now. All 12 signs live in a JSON bootstrap
        # blob: <script id="hp-bootstrap">{... data.rashifal.signs[] ...}</script>
        bootstrap_match = re.search(
            r'<script[^>]+id=["\']hp-bootstrap["\'][^>]*>(.*?)</script>',
            response.text, re.DOTALL
        )
        if bootstrap_match:
            try:
                bootstrap = _json.loads(bootstrap_match.group(1))
            except ValueError:
                bootstrap = {}

            rashifal = (bootstrap.get('data') or {}).get('rashifal') or {}
            entry = next(
                (item for item in (rashifal.get('signs') or [])
                 if str(item.get('slug', '')).lower() == target_slug),
                None
            )
            if entry:
                description = entry.get('descEn') or entry.get('descNp') or ''
                description = description.replace('\u200b', '').replace('\xa0', ' ')
                horoscope_data['description'] = re.sub(r'\s+', ' ', description).strip()
                horoscope_data['nepali_sign'] = entry.get('np') or nepali_name
                horoscope_data['link'] = f"{base_url}/rashifal/{target_slug}"

        if not horoscope_data['description']:
            horoscope_data['description'] = f"Today is auspicious for {sign.capitalize()} sign. Your day will be filled with positive energy."

        if not horoscope_data['image']:
            zodiac_images = {
                'aries': 'https://via.placeholder.com/120x120/ff6b6b/ffffff?text=♈',
                'taurus': 'https://via.placeholder.com/120x120/4ecdc4/ffffff?text=♉',
                'gemini': 'https://via.placeholder.com/120x120/45b7d1/ffffff?text=♊',
                'cancer': 'https://via.placeholder.com/120x120/96ceb4/ffffff?text=♋',
                'leo': 'https://via.placeholder.com/120x120/feca57/ffffff?text=♌',
                'virgo': 'https://via.placeholder.com/120x120/ff9ff3/ffffff?text=♍',
                'libra': 'https://via.placeholder.com/120x120/54a0ff/ffffff?text=♎',
                'scorpio': 'https://via.placeholder.com/120x120/5f27cd/ffffff?text=♏',
                'sagittarius': 'https://via.placeholder.com/120x120/00d2d3/ffffff?text=♐',
                'capricorn': 'https://via.placeholder.com/120x120/ff9f43/ffffff?text=♑',
                'aquarius': 'https://via.placeholder.com/120x120/10ac84/ffffff?text=♒',
                'pisces': 'https://via.placeholder.com/120x120/5f27cd/ffffff?text=♓'
            }
            horoscope_data['image'] = zodiac_images.get(sign, 'https://via.placeholder.com/120x120/17a2b8/ffffff?text=⭐')

        # Generate random lucky elements (LEARNING PURPOSE ONLY - NOT FROM HAMRO PATRO)
        lucky_numbers = [1, 3, 7, 9, 11, 13, 17, 21, 25, 33, 37, 41, 45, 49, 51, 55, 59, 63, 67, 71, 75, 79, 83, 87, 91, 95, 99]
        lucky_colors = ['Red', 'Blue', 'Green', 'Yellow', 'White', 'Black', 'Pink', 'Orange', 'Purple', 'Brown']
        lucky_times = ['6:00 AM', '9:00 AM', '12:00 PM', '3:00 PM', '6:00 PM', '9:00 PM']
        moods = ['Positive', 'Excited', 'Calm', 'Confident', 'Happy', 'Optimistic']
        compatibilities = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']

        horoscope_data['lucky_number'] = random.choice(lucky_numbers)
        horoscope_data['lucky_color'] = random.choice(lucky_colors)
        horoscope_data['lucky_time'] = random.choice(lucky_times)
        horoscope_data['mood'] = random.choice(moods)
        horoscope_data['compatibility'] = random.choice(compatibilities)

        return {
            'success': True,
            'data': horoscope_data,
            'source': 'Hamro Patro',
            'scraped_at': horoscope_data['scraped_at']
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'data': None,
            'source': 'Hamro Patro',
            'scraped_at': datetime.now().isoformat()
        }


@csrf_exempt
@require_http_methods(["GET"])
def weather_api(request):
    """API endpoint to get weather data for a city"""
    import requests
    from django.conf import settings
    
    city = request.GET.get('city', '').strip()
    
    if not city:
        return JsonResponse({
            'success': False,
            'error': 'City name is required'
        }, status=400)
    
    try:
        # Using OpenWeatherMap API (free tier)
        # You can get a free API key from https://openweathermap.org/api
        api_key = get_secret('OPENWEATHER_API_KEY', default=getattr(settings, 'OPENWEATHER_API_KEY', None))
        
        if not api_key:
            # Fallback: Use a free weather API that doesn't require key
            # Using wttr.in as a fallback (free, no API key needed)
            try:
                url = f"https://wttr.in/{city}?format=j1"
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                data = response.json()
                
                current = data.get('current_condition', [{}])[0]
                location = data.get('nearest_area', [{}])[0]
                
                weather_data = {
                    'success': True,
                    'city': location.get('areaName', [{}])[0].get('value', city),
                    'country': location.get('country', [{}])[0].get('value', ''),
                    'temperature': current.get('temp_C', 'N/A'),
                    'feels_like': current.get('FeelsLikeC', 'N/A'),
                    'description': current.get('weatherDesc', [{}])[0].get('value', 'N/A'),
                    'humidity': current.get('humidity', 'N/A'),
                    'wind_speed': current.get('windspeedKmph', 'N/A'),
                    'wind_direction': current.get('winddir16Point', 'N/A'),
                    'visibility': current.get('visibility', 'N/A'),
                    'pressure': current.get('pressure', 'N/A'),
                    'icon': get_weather_icon(current.get('weatherCode', '113')),
                    'source': 'wttr.in'
                }
                
                return JsonResponse(weather_data)
            except Exception as e:
                return JsonResponse({
                    'success': False,
                    'error': f'Failed to fetch weather: {str(e)}'
                }, status=500)
        
        # Use OpenWeatherMap API if key is available
        url = f"http://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': city,
            'appid': api_key,
            'units': 'metric'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        weather_data = {
            'success': True,
            'city': data.get('name', city),
            'country': data.get('sys', {}).get('country', ''),
            'temperature': round(data.get('main', {}).get('temp', 0)),
            'feels_like': round(data.get('main', {}).get('feels_like', 0)),
            'description': data.get('weather', [{}])[0].get('description', '').title(),
            'humidity': data.get('main', {}).get('humidity', 0),
            'wind_speed': round(data.get('wind', {}).get('speed', 0) * 3.6),  # Convert m/s to km/h
            'wind_direction': get_wind_direction(data.get('wind', {}).get('deg', 0)),
            'visibility': round((data.get('visibility', 0) / 1000), 1) if data.get('visibility') else 'N/A',
            'pressure': data.get('main', {}).get('pressure', 0),
            'icon': data.get('weather', [{}])[0].get('icon', '01d'),
            'source': 'OpenWeatherMap'
        }
        
        return JsonResponse(weather_data)
        
    except requests.exceptions.RequestException as e:
        return JsonResponse({
            'success': False,
            'error': f'Failed to fetch weather data: {str(e)}'
        }, status=500)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'An error occurred: {str(e)}'
        }, status=500)

def get_weather_icon(weather_code):
    """Convert wttr.in weather code to icon class"""
    # Weather code mapping for wttr.in
    icon_map = {
        '113': 'fa-sun',  # Sunny
        '116': 'fa-cloud-sun',  # Partly cloudy
        '119': 'fa-cloud',  # Cloudy
        '122': 'fa-cloud',  # Overcast
        '143': 'fa-smog',  # Mist
        '176': 'fa-cloud-rain',  # Patchy rain
        '179': 'fa-cloud-snow',  # Patchy snow
        '182': 'fa-snowflake',  # Patchy sleet
        '185': 'fa-cloud-rain',  # Patchy freezing drizzle
        '200': 'fa-bolt',  # Thundery outbreaks
        '227': 'fa-wind',  # Blowing snow
        '230': 'fa-snowflake',  # Blizzard
        '248': 'fa-smog',  # Fog
        '260': 'fa-smog',  # Freezing fog
        '263': 'fa-cloud-rain',  # Patchy light drizzle
        '266': 'fa-cloud-rain',  # Light drizzle
        '281': 'fa-cloud-rain',  # Freezing drizzle
        '284': 'fa-cloud-rain',  # Heavy freezing drizzle
        '293': 'fa-cloud-rain',  # Patchy light rain
        '296': 'fa-cloud-rain',  # Light rain
        '299': 'fa-cloud-rain',  # Moderate rain
        '302': 'fa-cloud-rain',  # Heavy rain
        '305': 'fa-cloud-rain',  # Moderate rain
        '308': 'fa-cloud-rain',  # Heavy rain
        '311': 'fa-cloud-rain',  # Light freezing rain
        '314': 'fa-cloud-rain',  # Moderate or heavy freezing rain
        '317': 'fa-cloud-rain',  # Light sleet
        '320': 'fa-cloud-rain',  # Moderate or heavy sleet
        '323': 'fa-snowflake',  # Patchy light snow
        '326': 'fa-snowflake',  # Light snow
        '329': 'fa-snowflake',  # Patchy moderate snow
        '332': 'fa-snowflake',  # Moderate snow
        '335': 'fa-snowflake',  # Patchy heavy snow
        '338': 'fa-snowflake',  # Heavy snow
        '350': 'fa-snowflake',  # Ice pellets
        '353': 'fa-cloud-rain',  # Light rain shower
        '356': 'fa-cloud-rain',  # Moderate or heavy rain shower
        '359': 'fa-cloud-rain',  # Torrential rain shower
        '362': 'fa-cloud-rain',  # Light sleet showers
        '365': 'fa-cloud-rain',  # Moderate or heavy sleet showers
        '368': 'fa-snowflake',  # Light snow showers
        '371': 'fa-snowflake',  # Moderate or heavy snow showers
        '374': 'fa-snowflake',  # Light showers of ice pellets
        '377': 'fa-snowflake',  # Moderate or heavy showers of ice pellets
        '386': 'fa-bolt',  # Patchy light rain with thunder
        '389': 'fa-bolt',  # Moderate or heavy rain with thunder
        '392': 'fa-bolt',  # Patchy light snow with thunder
        '395': 'fa-bolt',  # Moderate or heavy snow with thunder
    }
    return icon_map.get(str(weather_code), 'fa-sun')

def get_wind_direction(degrees):
    """Convert wind direction in degrees to cardinal direction"""
    if degrees is None:
        return 'N/A'
    directions = ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW', 'W', 'WNW', 'NW', 'NNW']
    index = round(degrees / 22.5) % 16
    return directions[index]

@csrf_exempt
@require_http_methods(["GET"])
def portfolio_data_api(request):
    """API endpoint to fetch all portfolio data from agent.py"""
    try:
        # Get portfolio data from agent.py only
        from myportfolioagent.agent import get_portfolio_data
        portfolio_data = get_portfolio_data()
        
        return JsonResponse(portfolio_data)
    except Exception as e:
        return JsonResponse({
            'error': 'Failed to fetch portfolio data',
            'message': str(e)
        }, status=500)

_GREETING_RE = re.compile(r"^\s*(hi+|hello+|hey+|hiya|namaste|namaskar|yo|good (morning|afternoon|evening))\b[\s!.?]*$", re.I)
_CONTACT_RE = re.compile(r"\b(contact|reach|email|e-mail|mail you|phone|number|call you|linkedin|github|hire|get in touch)\b", re.I)
_FALLBACK_MODEL = 'gemini-3.5-flash-lite'
_genai_clients = {}


def _contact_lines():
    info = PersonalInfo.objects.filter(is_active=True).first()
    if not info:
        return []
    lines = [f"- Email: {info.email}"]
    if info.phone:
        lines.append(f"- Phone: {info.phone}")
    if info.linkedin_url:
        lines.append(f"- LinkedIn: {info.linkedin_url}")
    if info.github_url:
        lines.append(f"- GitHub: {info.github_url}")
    return lines


def _instant_reply(message):
    if _GREETING_RE.match(message):
        return "Hi! I'm Prasiddha's assistant. Ask me about my work, projects, stack, or how to reach me."
    if _CONTACT_RE.search(message) and len(message) <= 80:
        lines = _contact_lines()
        if lines:
            return "Here's how to reach me:\n" + "\n".join(lines)
    return None


def _clean_history(raw):
    history = []
    if isinstance(raw, list):
        for turn in raw[-6:]:
            if isinstance(turn, dict) and turn.get('role') in ('user', 'bot') and isinstance(turn.get('text'), str):
                history.append({'role': turn['role'], 'text': turn['text'][:600]})
    return history


def _generate(api_key, model_name, prompt):
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        genai = None
    if genai is not None:
        try:
            client = _genai_clients.get(api_key)
            if client is None:
                client = _genai_clients[api_key] = genai.Client(
                    api_key=api_key, http_options=types.HttpOptions(api_version='v1beta'))
            config = types.GenerateContentConfig(max_output_tokens=700)
            if model_name.startswith('gemini-2.5') and 'flash' in model_name:
                config.thinking_config = types.ThinkingConfig(thinking_budget=0)
            return client.models.generate_content(model=model_name, contents=prompt, config=config).text
        except Exception as exc:
            print(f"google-genai {model_name} failed, trying google-generativeai: {exc!r}")
    import google.generativeai as legacy
    legacy.configure(api_key=api_key)
    return legacy.GenerativeModel(model_name).generate_content(prompt).text


@csrf_exempt
@require_http_methods(["POST"])
def chat_api(request):
    """Answer a chat message: instant replies for greetings and contact, Gemini otherwise."""
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
    user_message = str(data.get('message', '')).strip()[:500]
    if not user_message:
        return JsonResponse({'success': False, 'error': 'Message is required'}, status=400)

    instant = _instant_reply(user_message)
    if instant:
        return JsonResponse({'success': True, 'response': instant, 'source': 'instant'})

    from myportfolioagent.agent import root_agent, get_agent_prompt
    api_key = (get_secret('GOOGLE_API_KEY') or get_secret('GEMINI_API_KEY')
               or getattr(settings, 'GOOGLE_API_KEY', None) or getattr(settings, 'GEMINI_API_KEY', None))
    if not api_key:
        return JsonResponse({'success': True, 'response': "The assistant isn't configured right now. You can reach me directly:\n" + "\n".join(_contact_lines())})

    chat_config = ChatConfiguration.objects.filter(is_active=True).first()
    primary = (chat_config.ai_model if chat_config and chat_config.ai_model else None) or getattr(root_agent, 'model', 'gemini-2.5-flash')
    prompt = get_agent_prompt(user_message, history=_clean_history(data.get('history')))
    for model_name in dict.fromkeys([primary, _FALLBACK_MODEL]):
        try:
            text = (_generate(api_key, model_name, prompt) or '').strip()
            if text:
                return JsonResponse({'success': True, 'response': text, 'source': model_name})
        except Exception as exc:
            print(f"Chat model {model_name} failed: {exc!r}")
    return JsonResponse({'success': True, 'response': "I couldn't answer that just now. Please try again, or reach me directly:\n" + "\n".join(_contact_lines())})


def get_client_ip(request):
    """Get client IP address from request"""
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


@csrf_exempt
@require_http_methods(["POST"])
def like_post(request, post_id):
    """API endpoint to like a post"""
    try:
        data = json.loads(request.body)
        post = Post.objects.get(id=post_id, is_active=True)
        ip_address = get_client_ip(request)
        name = data.get('name', '').strip()
        
        if not name:
            return JsonResponse({
                'success': False,
                'error': 'Name is required'
            }, status=400)
        
        # Check if already liked
        like, created = PostLike.objects.get_or_create(
            post=post,
            ip_address=ip_address,
            defaults={'name': name}
        )
        
        if created:
            likes_count = post.get_likes_count()
            return JsonResponse({
                'success': True,
                'liked': True,
                'likes_count': likes_count,
                'message': 'Post liked successfully'
            })
        else:
            # Unlike (remove like)
            like.delete()
            likes_count = post.get_likes_count()
            return JsonResponse({
                'success': True,
                'liked': False,
                'likes_count': likes_count,
                'message': 'Post unliked'
            })
    except Post.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Post not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def comment_post(request, post_id):
    """API endpoint to add a comment to a post"""
    try:
        data = json.loads(request.body)
        post = Post.objects.get(id=post_id, is_active=True)
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip() or 'anonymous@example.com'  # Default email if not provided
        comment_text = data.get('comment', '').strip()
        
        if not name or not comment_text:
            return JsonResponse({
                'success': False,
                'error': 'Name and comment are required'
            }, status=400)
        
        comment = PostComment.objects.create(
            post=post,
            name=name,
            email=email,
            comment=comment_text,
            is_approved=True
        )
        
        return JsonResponse({
            'success': True,
            'comment': {
                'id': comment.id,
                'name': comment.name,
                'comment': comment.comment,
                'created_at': comment.created_at.strftime('%B %d, %Y at %I:%M %p')
            },
            'message': 'Comment added successfully'
        })
    except Post.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Post not found'
        }, status=404)
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["GET"])
def check_post_like(request, post_id):
    """Check if current user has liked a post"""
    try:
        post = Post.objects.get(id=post_id, is_active=True)
        ip_address = get_client_ip(request)
        
        has_liked = PostLike.objects.filter(post=post, ip_address=ip_address).exists()
        
        return JsonResponse({
            'success': True,
            'has_liked': has_liked,
            'likes_count': post.get_likes_count()
        })
    except Post.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Post not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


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


@require_http_methods(["GET"])
def manifest_json(request):
    """
    Serve manifest.json at root URL for PWA/Play Store
    Works in both development and production environments
    """
    from django.http import HttpResponse
    import json
    
    # Try multiple possible locations for manifest.json
    # 1. Development: static/manifest.json
    # 2. Production: staticfiles/manifest.json (after collectstatic)
    possible_paths = []
    
    # Add BASE_DIR/static/manifest.json (development)
    base_static_path = os.path.join(settings.BASE_DIR, 'static', 'manifest.json')
    possible_paths.append(base_static_path)
    
    # Add STATIC_ROOT/manifest.json (production after collectstatic)
    if hasattr(settings, 'STATIC_ROOT') and settings.STATIC_ROOT:
        static_root_path = os.path.join(settings.STATIC_ROOT, 'manifest.json')
        possible_paths.append(static_root_path)
    
    # Also check STATICFILES_DIRS
    if hasattr(settings, 'STATICFILES_DIRS') and settings.STATICFILES_DIRS:
        for static_dir in settings.STATICFILES_DIRS:
            static_dir_path = os.path.join(static_dir, 'manifest.json')
            possible_paths.append(static_dir_path)
    
    manifest_path = None
    for path in possible_paths:
        if os.path.exists(path):
            manifest_path = path
            break
    
    if not manifest_path:
        # Return detailed error for debugging
        error_msg = f"Manifest file not found. Checked paths: {possible_paths}"
        print(f"Manifest error: {error_msg}")
        raise Http404(error_msg)
    
    try:
        with open(manifest_path, 'r', encoding='utf-8') as f:
            manifest_content = json.load(f)
        
        response = HttpResponse(
            json.dumps(manifest_content, indent=2),
            content_type='application/manifest+json'
        )
        response['Access-Control-Allow-Origin'] = '*'
        response['Cache-Control'] = 'public, max-age=3600'
        return response
    except json.JSONDecodeError as e:
        error_msg = f"Invalid JSON in manifest file: {str(e)}"
        print(f"Manifest JSON error: {error_msg}")
        raise Http404(error_msg)
    except Exception as e:
        error_msg = f"Error loading manifest: {str(e)}"
        print(f"Manifest load error: {error_msg}")
        raise Http404(error_msg)




# Uploaded pages run in a sandboxed, opaque origin so their scripts can't use the
# visitor's session on this site (admin included).
SHARED_PAGE_CSP = ("sandbox allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox "
                   "allow-modals allow-downloads")


def shared_page(request, name):
    """Serve an uploaded HTML page at /<name>. Unlisted: not in nav or sitemap, and noindex."""
    from django.http import HttpResponse, HttpResponsePermanentRedirect
    from django.urls import Resolver404, resolve
    from .models import SharedPage
    page = SharedPage.objects.filter(name=name, is_active=True).first()
    if page is None:
        # Keep APPEND_SLASH behaviour for real routes, e.g. /admin -> /admin/.
        try:
            if resolve(f'/{name}/').url_name != 'shared_page':
                return HttpResponsePermanentRedirect(f'/{name}/')
        except Resolver404:
            pass
        raise Http404('Page not found')
    try:
        with page.html_file.open('rb') as fh:
            body = fh.read()
    except (FileNotFoundError, OSError):
        raise Http404('Page not found')
    response = HttpResponse(body, content_type='text/html; charset=utf-8')
    response['Content-Security-Policy'] = SHARED_PAGE_CSP
    response['X-Robots-Tag'] = 'noindex, nofollow'
    response['Referrer-Policy'] = 'no-referrer'
    response['Cache-Control'] = 'no-cache'
    response['X-Frame-Options'] = 'SAMEORIGIN'
    return response
