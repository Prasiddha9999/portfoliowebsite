"""
Management command to populate interests/hobbies
"""
from django.core.management.base import BaseCommand
from main.models import Interest


class Command(BaseCommand):
    help = 'Populate interests and hobbies'

    def handle(self, *args, **options):
        interests_data = [
            # Travel
            {'title': 'Pokhara Lakeside', 'category': 'travel', 'icon': 'fas fa-water', 'order': 1},
            {'title': 'Laddhak, Baralacha Pass, Manali', 'category': 'travel', 'icon': 'fas fa-mountain', 'order': 2},
            {'title': 'Nagarkot', 'category': 'travel', 'icon': 'fas fa-mountain', 'order': 3},
            {'title': 'Bandipur Cultural Tour', 'category': 'travel', 'icon': 'fas fa-landmark', 'order': 4},
            
            # Food
            {'title': 'KFC', 'category': 'food', 'icon': 'fas fa-drumstick-bite', 'order': 1},
            {'title': 'Burgers', 'category': 'food', 'icon': 'fas fa-hamburger', 'order': 2},
            {'title': 'Nepali Mutton Thakali Set', 'category': 'food', 'icon': 'fas fa-utensils', 'order': 3},
            {'title': 'Mutton Momo', 'category': 'food', 'icon': 'fas fa-circle', 'order': 4},
            {'title': 'Chicken Sekuwa', 'category': 'food', 'icon': 'fas fa-fire-alt', 'order': 5},
            {'title': 'Pizza', 'category': 'food', 'icon': 'fas fa-pizza-slice', 'order': 6},
            {'title': 'Newari Khaja Set', 'category': 'food', 'icon': 'fas fa-bowl-food', 'order': 7},
            {'title': 'Chicken Biryani', 'category': 'food', 'icon': 'fas fa-bowl-rice', 'order': 8},
            {'title': 'Aloo Paratha', 'category': 'food', 'icon': 'fas fa-bread-slice', 'order': 9},
            {'title': 'Chowmein', 'category': 'food', 'icon': 'fas fa-bowl-rice', 'order': 10},
            
            # Sports
            {'title': 'Badminton', 'category': 'sports', 'icon': 'fas fa-table-tennis', 'order': 1},
            {'title': 'Carrom', 'category': 'sports', 'icon': 'fas fa-circle', 'order': 2},
            {'title': 'Pool', 'category': 'sports', 'icon': 'fas fa-circle', 'order': 3},
            {'title': 'Cricket', 'category': 'sports', 'icon': 'fas fa-baseball-ball', 'order': 4},
            {'title': 'Football', 'category': 'sports', 'icon': 'fas fa-futbol', 'order': 5},
            {'title': 'Cycling', 'category': 'sports', 'icon': 'fas fa-bicycle', 'order': 6},
            {'title': 'Hiking / Trekking', 'category': 'sports', 'icon': 'fas fa-hiking', 'order': 7},
            
            # Music
            {'title': 'Songs by Sushant KC', 'category': 'music', 'icon': 'fas fa-music', 'order': 1},
            {'title': 'Songs by Arijit Singh', 'category': 'music', 'icon': 'fas fa-music', 'order': 2},
            {'title': 'Lo-Fi Chill Beats', 'category': 'music', 'icon': 'fas fa-headphones', 'order': 3},
            {'title': 'Nepali Acoustic Songs', 'category': 'music', 'icon': 'fas fa-guitar', 'order': 4},
            {'title': 'Bollywood Romantic Songs', 'category': 'music', 'icon': 'fas fa-heart', 'order': 5},
            {'title': 'Imagine Dragons', 'category': 'music', 'icon': 'fas fa-music', 'order': 6},
            {'title': 'Instrumental Focus Music', 'category': 'music', 'icon': 'fas fa-piano', 'order': 7},
            {'title': 'Slow Pop', 'category': 'music', 'icon': 'fas fa-music', 'order': 8},
            {'title': 'Soft Rock', 'category': 'music', 'icon': 'fas fa-guitar', 'order': 9},
            
            # Gaming
            {'title': 'GTA 5', 'category': 'gaming', 'icon': 'fas fa-gamepad', 'order': 1},
            {'title': 'DLS 2025', 'category': 'gaming', 'icon': 'fas fa-futbol', 'order': 2},
            {'title': 'FIFA', 'category': 'gaming', 'icon': 'fas fa-futbol', 'order': 3},
            {'title': 'Asphalt 9', 'category': 'gaming', 'icon': 'fas fa-car', 'order': 4},
        ]
        
        created_count = 0
        updated_count = 0
        
        for interest_data in interests_data:
            interest, created = Interest.objects.update_or_create(
                title=interest_data['title'],
                defaults={
                    'category': interest_data['category'],
                    'icon': interest_data['icon'],
                    'order': interest_data['order'],
                    'is_active': True,
                }
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created: {interest.title}')
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'Updated: {interest.title}')
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully processed {len(interests_data)} interests. '
                f'Created: {created_count}, Updated: {updated_count}'
            )
        )

