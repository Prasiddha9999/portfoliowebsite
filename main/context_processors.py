from .models import ChatConfiguration, PersonalInfo, SiteConfiguration


def site(request):
    """Site-wide data for the shared base template: identity, chat widget and SEO defaults."""
    personal_info = PersonalInfo.objects.filter(is_active=True).first()
    name = personal_info.name if personal_info else "Prasiddha Regmi"
    role = personal_info.title if personal_info else "Software Engineer"
    image = None
    if personal_info and personal_info.profile_image:
        image = request.build_absolute_uri(personal_info.profile_image.url)
    return {
        "personal_info": personal_info,
        "site_config": SiteConfiguration.objects.filter(is_active=True).first(),
        "chat_config": ChatConfiguration.objects.filter(is_active=True).first(),
        "site_name": name,
        "canonical_url": request.build_absolute_uri(request.path),
        "default_seo": {
            "title": f"{name} · {role}",
            "description": (personal_info.bio[:155] if personal_info else "Software engineer portfolio."),
            "image": image,
        },
    }
