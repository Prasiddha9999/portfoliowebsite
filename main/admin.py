from django.contrib import admin
from .models import (
    Contact, Education, Experience, Project, About, DailyHoroscope,
    PersonalInfo, Skill, Service, SiteConfiguration, Expertise, ChatConfiguration, Interest,
    Post, PostComment, PostLike, SharedPage
)

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'
    ordering = ('-created_at',)


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ('degree', 'institution', 'period', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('degree', 'institution', 'description')
    list_editable = ('order', 'is_active')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('order', '-created_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('degree', 'institution', 'period', 'description')
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ('title', 'company', 'period', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'company', 'responsibilities')
    list_editable = ('order', 'is_active')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('order', '-created_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'company', 'period')
        }),
        ('Job Details', {
            'fields': ('responsibilities',),
            'description': 'Enter each responsibility on a new line'
        }),
        ('Display Settings', {
            'fields': ('order', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'order', 'is_featured', 'is_active', 'created_at')
    list_filter = ('is_featured', 'is_active', 'category', 'created_at')
    search_fields = ('title', 'description', 'technologies')
    list_editable = ('order', 'is_featured', 'is_active')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('order', '-created_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'category')
        }),
        ('Media & Links', {
            'fields': ('image', 'demo_link', 'code_link')
        }),
        ('Technical Details', {
            'fields': ('technologies',),
            'description': 'Enter technologies separated by commas (e.g., Python, Django, JavaScript)'
        }),
        ('Display Settings', {
            'fields': ('order', 'is_featured', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        """Custom save to handle image uploads"""
        super().save_model(request, obj, form, change)


@admin.register(About)
class AboutAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('title', 'description')
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Content', {
            'fields': ('title', 'description')
        }),
        ('Media', {
            'fields': ('photo',)
        }),
        ('Settings', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_add_permission(self, request):
        """Limit to one About instance, but allow if none exists"""
        if About.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion if it's the only About instance"""
        if About.objects.count() <= 1:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(DailyHoroscope)
class DailyHoroscopeAdmin(admin.ModelAdmin):
    list_display = ('zodiac_sign', 'date', 'mood', 'lucky_number', 'lucky_color', 'is_active', 'updated_at')
    list_filter = ('zodiac_sign', 'date', 'mood', 'is_active', 'created_at')
    search_fields = ('zodiac_sign', 'description', 'lucky_color', 'compatibility')
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-date', 'zodiac_sign')
    date_hierarchy = 'date'

    fieldsets = (
        ('Basic Information', {
            'fields': ('zodiac_sign', 'date', 'is_active')
        }),
        ('Horoscope Content', {
            'fields': ('description',),
            'description': 'Write the main horoscope prediction for this zodiac sign'
        }),
        ('Lucky Information', {
            'fields': ('lucky_number', 'lucky_color', 'lucky_time', 'mood'),
            'description': 'Set lucky numbers, colors, and other positive attributes'
        }),
        ('Compatibility', {
            'fields': ('compatibility',),
            'description': 'Optional: Best compatibility zodiac sign for today'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        """Show most recent horoscopes first"""
        return super().get_queryset(request).select_related()

    def save_model(self, request, obj, form, change):
        """Custom save with validation"""
        super().save_model(request, obj, form, change)

    actions = ['duplicate_for_today', 'mark_active', 'mark_inactive']

    def duplicate_for_today(self, request, queryset):
        """Duplicate selected horoscopes for today's date"""
        from django.utils import timezone
        today = timezone.now().date()

        duplicated = 0
        for horoscope in queryset:
            # Check if horoscope for this sign already exists for today
            if not DailyHoroscope.objects.filter(zodiac_sign=horoscope.zodiac_sign, date=today).exists():
                DailyHoroscope.objects.create(
                    zodiac_sign=horoscope.zodiac_sign,
                    date=today,
                    description=horoscope.description,
                    lucky_number=horoscope.lucky_number,
                    lucky_color=horoscope.lucky_color,
                    lucky_time=horoscope.lucky_time,
                    mood=horoscope.mood,
                    compatibility=horoscope.compatibility,
                    is_active=True
                )
                duplicated += 1

        self.message_user(request, f'Successfully duplicated {duplicated} horoscopes for today.')
    duplicate_for_today.short_description = "Duplicate selected horoscopes for today"

    def mark_active(self, request, queryset):
        """Mark selected horoscopes as active"""
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} horoscopes marked as active.')
    mark_active.short_description = "Mark selected horoscopes as active"

    def mark_inactive(self, request, queryset):
        """Mark selected horoscopes as inactive"""
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} horoscopes marked as inactive.')
    mark_inactive.short_description = "Mark selected horoscopes as inactive"


@admin.register(PersonalInfo)
class PersonalInfoAdmin(admin.ModelAdmin):
    list_display = ('name', 'title', 'email', 'phone', 'is_active', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'title', 'email')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'title', 'bio', 'profile_image', 'resume_file', 'is_active')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'location')
        }),
        ('Social Media Links', {
            'fields': ('linkedin_url', 'github_url', 'twitter_url', 'facebook_url', 'instagram_url'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'skill_type', 'order', 'is_active', 'has_image')
    list_filter = ('skill_type', 'is_active', 'created_at')
    search_fields = ('name', 'description')
    list_editable = ('order', 'is_active')
    ordering = ('skill_type', 'order', 'name')
    readonly_fields = ('created_at', 'updated_at', 'image_preview')

    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'skill_type', 'order', 'is_active'),
            'description': 'IMPORTANT: Add each skill separately! For example, add "AI", "Data Science", "ML", "DL" as separate entries, not "AI, Data Science, ML, DL" in one entry. Same for "C", "Java", "C#" - add each as a separate skill.'
        }),
        ('Image (Priority: URL first, then uploaded image)', {
            'fields': ('image_url', 'image', 'image_preview'),
            'description': 'Add image URL from internet (e.g., https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/python.svg). If URL fails, upload an image file. For languages, country flags will be used automatically.'
        }),
        ('Legacy Fields (Deprecated)', {
            'fields': ('proficiency', 'icon'),
            'classes': ('collapse',),
            'description': 'These fields are deprecated and not displayed on the website anymore.'
        }),
        ('Description', {
            'fields': ('description',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_image(self, obj):
        return bool(obj.image_url or obj.image)
    has_image.boolean = True
    has_image.short_description = 'Has Image'

    def image_preview(self, obj):
        if obj.image:
            return f'<img src="{obj.image.url}" style="max-width: 100px; max-height: 100px;" />'
        elif obj.image_url:
            return f'<img src="{obj.image_url}" style="max-width: 100px; max-height: 100px;" onerror="this.style.display=\'none\'" />'
        else:
            default_url = obj.get_default_image()
            return f'<p>No image set. Default will be used: <img src="{default_url}" style="max-width: 50px; max-height: 50px; vertical-align: middle;" onerror="this.style.display=\'none\'" /></p>'
    image_preview.allow_tags = True
    image_preview.short_description = 'Image Preview'


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('service_name', 'button_name', 'order', 'is_active', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('service_name', 'service_description', 'button_name')
    list_editable = ('order', 'is_active')
    ordering = ('order', 'service_name')

    fieldsets = (
        ('Service Information', {
            'fields': ('icon', 'service_name', 'service_description', 'order', 'is_active'),
            'description': 'Basic service information and display settings'
        }),
        ('Button Configuration', {
            'fields': ('button_name', 'button_link'),
            'description': 'Configure the action button for this service'
        }),
    )


@admin.register(Expertise)
class ExpertiseAdmin(admin.ModelAdmin):
    list_display = ('text', 'order', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('text',)
    list_editable = ('order', 'is_active')
    ordering = ('order', 'text')

    fieldsets = (
        ('Expertise Information', {
            'fields': ('text', 'order', 'is_active'),
            'description': 'Add expertise text that will appear in the hero section typing animation'
        }),
    )


@admin.register(SiteConfiguration)
class SiteConfigurationAdmin(admin.ModelAdmin):
    list_display = ('site_title', 'is_active', 'updated_at')
    list_filter = ('is_active', 'created_at')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Site Information', {
            'fields': ('site_title', 'site_description', 'logo', 'favicon', 'is_active')
        }),
        ('Navbar Button Image', {
            'fields': ('navbar_button_image_url', 'navbar_button_image'),
            'description': 'Add image URL from internet (e.g., https://cdn.jsdelivr.net/npm/simple-icons@v9/icons/menu.svg) or upload an image. URL takes precedence. Image will automatically adapt to light/dark mode.'
        }),
        ('Hero Section', {
            'fields': ('hero_title', 'hero_subtitle', 'hero_description')
        }),
        ('Footer', {
            'fields': ('footer_text',)
        }),
        ('Colors', {
            'fields': ('primary_color', 'secondary_color'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion if it's the only SiteConfiguration instance"""
        if SiteConfiguration.objects.count() <= 1:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(ChatConfiguration)
class ChatConfigurationAdmin(admin.ModelAdmin):
    list_display = ('header_text', 'ai_model', 'is_visible', 'is_active', 'updated_at')
    list_filter = ('is_visible', 'is_active', 'created_at')
    search_fields = ('header_text', 'description', 'first_message')
    list_editable = ('is_visible', 'is_active', 'ai_model')
    readonly_fields = ('created_at', 'updated_at')

    fieldsets = (
        ('Chat Display', {
            'fields': ('header_text', 'description', 'agent_photo', 'is_visible', 'is_active'),
            'description': 'Configure how the chat widget appears on the website'
        }),
        ('AI Configuration', {
            'fields': ('ai_model',),
            'description': 'Enter the AI model name to use for chat responses. You can type any Gemini model name (e.g., gemini-2.5-flash, gemini-1.5-pro) or any custom model name. Examples: gemini-2.5-flash, gemini-2.5-flash-exp, gemini-1.5-flash, gemini-1.5-pro, gemini-1.5-flash-8b, gemini-pro'
        }),
        ('Chat Content', {
            'fields': ('first_message',),
            'description': 'The initial greeting message shown when users open the chat'
        }),
        ('Styling', {
            'fields': ('primary_color',),
            'description': 'Customize the chat widget colors'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def has_delete_permission(self, request, obj=None):
        """Prevent deletion if it's the only ChatConfiguration instance"""
        if ChatConfiguration.objects.count() <= 1:
            return False
        return super().has_delete_permission(request, obj)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'content_preview', 'has_image', 'likes_count', 'comments_count', 'is_active', 'created_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('content',)
    list_editable = ('is_active',)
    readonly_fields = ('created_at', 'updated_at', 'likes_count', 'comments_count')
    ordering = ('-created_at',)

    fieldsets = (
        ('Post Content', {
            'fields': ('image', 'content', 'is_active'),
            'description': 'Create a post with image and/or text content'
        }),
        ('Statistics', {
            'fields': ('likes_count', 'comments_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def content_preview(self, obj):
        return obj.content[:50] + "..." if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'

    def has_image(self, obj):
        return bool(obj.image)
    has_image.boolean = True
    has_image.short_description = 'Has Image'

    def likes_count(self, obj):
        return obj.get_likes_count()
    likes_count.short_description = 'Likes'

    def comments_count(self, obj):
        return obj.get_comments_count()
    comments_count.short_description = 'Comments'


@admin.register(PostComment)
class PostCommentAdmin(admin.ModelAdmin):
    list_display = ('name', 'post_preview', 'comment_preview', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('name', 'email', 'comment', 'post__content')
    list_editable = ('is_approved',)
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    fieldsets = (
        ('Comment Details', {
            'fields': ('post', 'name', 'email', 'comment', 'is_approved')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def post_preview(self, obj):
        preview = obj.post.content[:30] + "..." if len(obj.post.content) > 30 else obj.post.content
        return preview
    post_preview.short_description = 'Post'

    def comment_preview(self, obj):
        return obj.comment[:50] + "..." if len(obj.comment) > 50 else obj.comment
    comment_preview.short_description = 'Comment'


@admin.register(PostLike)
class PostLikeAdmin(admin.ModelAdmin):
    list_display = ('post_preview', 'name', 'ip_address', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('post__content', 'ip_address', 'name')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)

    def post_preview(self, obj):
        preview = obj.post.content[:30] + "..." if len(obj.post.content) > 30 else obj.post.content
        return preview
    post_preview.short_description = 'Post'


@admin.register(Interest)
class InterestAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'icon', 'order', 'is_active', 'created_at')
    list_filter = ('category', 'is_active', 'created_at')
    search_fields = ('title', 'description')
    list_editable = ('order', 'is_active')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('category', 'order', 'title')

    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'category', 'description', 'icon', 'order', 'is_active'),
            'description': 'Add your interests and hobbies (e.g., Traveling, KFC, Chicken Burger, etc.)'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(SharedPage)
class SharedPageAdmin(admin.ModelAdmin):
    list_display = ['name', 'title', 'open_link', 'is_active', 'updated_at']
    list_filter = ['is_active']
    search_fields = ['name', 'title']
    readonly_fields = ['open_link', 'created_at', 'updated_at']
    fields = ['name', 'title', 'html_file', 'is_active', 'open_link', 'created_at', 'updated_at']

    @admin.display(description='Link')
    def open_link(self, obj):
        from django.utils.html import format_html
        if not obj or not obj.pk:
            return '-'
        return format_html('<a href="/{0}" target="_blank" rel="noopener">regmicode.com/{0}</a>', obj.name)

