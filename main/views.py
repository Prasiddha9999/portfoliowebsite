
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
from datetime import datetime
from .models import (
    Contact, Education, Experience, Project, About, DailyHoroscope,
    PersonalInfo, Skill, Service, SiteConfiguration, Expertise, ChatConfiguration, Interest,
    Post, PostComment, PostLike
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
    return render(request, 'main/index.html', context)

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
    from bs4 import BeautifulSoup
    from datetime import datetime
    import random
    
    try:
        # Normalize sign
        sign = sign.lower().strip()
        
        # Zodiac signs mapping (English to Nepali name and URL slug)
        zodiac_mapping = {
            'aries': {'nepali': 'मेष', 'url_slug': 'Mesh', 'nepali_slug': 'mesh'},
            'taurus': {'nepali': 'वृषभ', 'url_slug': 'Brish', 'nepali_slug': 'brish'},
            'gemini': {'nepali': 'मिथुन', 'url_slug': 'Mithun', 'nepali_slug': 'mithun'},
            'cancer': {'nepali': 'कर्कट', 'url_slug': 'Karkat', 'nepali_slug': 'karkat'},
            'leo': {'nepali': 'सिंह', 'url_slug': 'Sinha', 'nepali_slug': 'sinha'},
            'virgo': {'nepali': 'कन्या', 'url_slug': 'Kanya', 'nepali_slug': 'kanya'},
            'libra': {'nepali': 'तुला', 'url_slug': 'Tula', 'nepali_slug': 'tula'},
            'scorpio': {'nepali': 'वृश्चिक', 'url_slug': 'Brishchik', 'nepali_slug': 'brishchik'},
            'sagittarius': {'nepali': 'धनु', 'url_slug': 'Dhanu', 'nepali_slug': 'dhanu'},
            'capricorn': {'nepali': 'मकर', 'url_slug': 'Makar', 'nepali_slug': 'makar'},
            'aquarius': {'nepali': 'कुम्भ', 'url_slug': 'Kumbha', 'nepali_slug': 'kumbha'},
            'pisces': {'nepali': 'मीन', 'url_slug': 'Meen', 'nepali_slug': 'meen'}
        }
        
        # Check if sign is valid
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
        url_slug = sign_info['url_slug']
        base_url = "https://www.hamropatro.com"
        
        # Try the daily rashifal page first (where all signs are listed)
        url = f"{base_url}/rashifal"
        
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
        
        # Find the rashifal container
        rashifal_div = soup.find('div', id='rashifal')
        if not rashifal_div:
            # Try alternative: look for links with rashifal/daily/ in href
            all_links = soup.find_all('a', href=True)
            target_link = None
            for link in all_links:
                href = link.get('href', '')
                if f'rashifal/daily/{url_slug}' in href or f'rashifal/daily/{url_slug.lower()}' in href:
                    target_link = link
                    break
            
            if target_link:
                # Find the item div inside this link
                item_div = target_link.find('div', class_='item')
                if item_div:
                    # Find the desc div
                    desc_div = item_div.find('div', class_='desc')
                    if desc_div:
                        # Find the paragraph inside desc
                        p_tag = desc_div.find('p')
                        if p_tag:
                            horoscope_data['description'] = p_tag.get_text(strip=True)
                        
                        # Find image
                        img_tag = item_div.find('img')
                        if img_tag:
                            img_src = img_tag.get('src', '')
                            if img_src:
                                if img_src.startswith('/'):
                                    img_src = f"{base_url}{img_src}"
                                elif not img_src.startswith('http'):
                                    img_src = f"{base_url}/{img_src}"
                                horoscope_data['image'] = img_src
        else:
            # Look for links with the specific sign in the rashifal div
            links = rashifal_div.find_all('a', href=True)
            target_link = None
            
            for link in links:
                href = link.get('href', '')
                # Check if this link is for our sign
                if f'rashifal/daily/{url_slug}' in href or f'rashifal/daily/{url_slug.lower()}' in href or f'/{sign_info["nepali_slug"]}' in href:
                    target_link = link
                    break
                # Also check by Nepali name in h3
                h3_tag = link.find('h3')
                if h3_tag and nepali_name in h3_tag.get_text():
                    target_link = link
                    break
            
            if target_link:
                # Find the item div inside this link
                item_div = target_link.find('div', class_='item')
                if item_div:
                    # Find the desc div
                    desc_div = item_div.find('div', class_='desc')
                    if desc_div:
                        # Find the paragraph inside desc
                        p_tag = desc_div.find('p')
                        if p_tag:
                            horoscope_data['description'] = p_tag.get_text(strip=True)
                        
                        # Find image
                        img_tag = item_div.find('img')
                        if img_tag:
                            img_src = img_tag.get('src', '')
                            if img_src:
                                if img_src.startswith('/'):
                                    img_src = f"{base_url}{img_src}"
                                elif not img_src.startswith('http'):
                                    img_src = f"{base_url}/{img_src}"
                                horoscope_data['image'] = img_src
        
        # If still no description, try alternative: look for h3 with Nepali name and get next desc
        if not horoscope_data['description']:
            all_h3 = soup.find_all('h3')
            for h3 in all_h3:
                if nepali_name in h3.get_text():
                    # Find parent item div
                    item_div = h3.find_parent('div', class_='item')
                    if item_div:
                        desc_div = item_div.find('div', class_='desc')
                        if desc_div:
                            p_tag = desc_div.find('p')
                            if p_tag:
                                horoscope_data['description'] = p_tag.get_text(strip=True)
                            
                            # Find image
                            img_tag = item_div.find('img')
                            if img_tag:
                                img_src = img_tag.get('src', '')
                                if img_src:
                                    if img_src.startswith('/'):
                                        img_src = f"{base_url}{img_src}"
                                    elif not img_src.startswith('http'):
                                        img_src = f"{base_url}/{img_src}"
                                    horoscope_data['image'] = img_src
                    break
        
        # Generate fallback data if scraping fails
        if not horoscope_data['description']:
            horoscope_data['description'] = f"Today is auspicious for {sign.capitalize()} sign. Your day will be filled with positive energy."
        
        # Add fallback image if no image found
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
        api_key = getattr(settings, 'OPENWEATHER_API_KEY', None)
        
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

@csrf_exempt
@require_http_methods(["POST"])
def chat_api(request):
    """API endpoint to handle chat messages using MyPortfolioAgent"""
    import json
    import asyncio
    import uuid
    
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return JsonResponse({
                'success': False,
                'error': 'Message is required'
            }, status=400)
        
        # Import agent - it has the prompt, we just need to get the full prompt with data
        from myportfolioagent.agent import root_agent, get_agent_prompt
        
        # Get response using Gemini API directly
        try:
            import google.generativeai as genai
            import os
            
            # Get API key from environment or use default
            api_key = os.environ.get('GOOGLE_API_KEY') or os.environ.get('GEMINI_API_KEY')
            if not api_key:
                # Try to get from Django settings
                from django.conf import settings
                api_key = getattr(settings, 'GOOGLE_API_KEY', None) or getattr(settings, 'GEMINI_API_KEY', None)
            
            if api_key:
                genai.configure(api_key=api_key)
                
                # Get model name from ChatConfiguration (database) or fallback to agent.py
                chat_config = ChatConfiguration.objects.filter(is_active=True).first()
                if chat_config and chat_config.ai_model:
                    model_name = chat_config.ai_model
                else:
                    # Fallback to agent.py model
                    model_name = root_agent.model if hasattr(root_agent, 'model') else 'gemini-2.5-flash-exp'
                
                # Get full prompt from agent.py (includes instruction + user message + portfolio data)
                prompt = get_agent_prompt(user_message)
                
                # Use the model from database or fallback
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                agent_response = response.text.strip() if hasattr(response, 'text') else str(response)
            else:
                # No API key found - return error message
                agent_response = "I apologize, but the API key is not configured. Please contact the administrator."
                
            if not agent_response or not agent_response.strip():
                agent_response = "I apologize, but I couldn't generate a response. Please try again."
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            agent_response = f"I apologize, but I encountered an error: {str(e)}. Please try again."
            print(f"Agent error: {error_details}")
        
        return JsonResponse({
            'success': True,
            'response': agent_response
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


