"""
Management command to populate the database with sample menu data.
Run with: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from restaurant.models import Category, MenuItem


SAMPLE_DATA = [
    {
        'category': ('Starters', '🥗'),
        'items': [
            {
                'name': 'Crispy Calamari',
                'description': 'Tender calamari rings lightly fried in seasoned breadcrumbs, served with a zesty lemon aioli.',
                'price': '9.99',
                'is_popular': True,
                'is_vegetarian': False,
                'prep_time': 12,
            },
            {
                'name': 'Bruschetta al Pomodoro',
                'description': 'Toasted sourdough topped with heirloom tomatoes, fresh basil, garlic and a drizzle of extra-virgin olive oil.',
                'price': '7.50',
                'is_popular': False,
                'is_vegetarian': True,
                'prep_time': 8,
            },
            {
                'name': 'Loaded Potato Skins',
                'description': 'Crispy potato shells loaded with melted cheddar, crispy bacon bits, and finished with sour cream.',
                'price': '8.75',
                'is_popular': True,
                'is_vegetarian': False,
                'prep_time': 15,
            },
        ]
    },
    {
        'category': ('Burgers', '🍔'),
        'items': [
            {
                'name': 'Classic Smash Burger',
                'description': 'Two smashed beef patties with American cheese, pickles, onions and our secret sauce on a toasted brioche bun.',
                'price': '14.99',
                'is_popular': True,
                'is_vegetarian': False,
                'prep_time': 18,
            },
            {
                'name': 'BBQ Bacon Burger',
                'description': 'Juicy beef patty with crispy bacon, aged cheddar, caramelised onions and smoky BBQ sauce.',
                'price': '16.50',
                'is_popular': True,
                'is_vegetarian': False,
                'prep_time': 20,
            },
            {
                'name': 'Garden Veggie Burger',
                'description': 'House-made black bean and quinoa patty with avocado, lettuce, tomato and chipotle mayo.',
                'price': '13.50',
                'is_popular': False,
                'is_vegetarian': True,
                'prep_time': 15,
            },
        ]
    },
    {
        'category': ('Pizza', '🍕'),
        'items': [
            {
                'name': 'Margherita Classica',
                'description': 'San Marzano tomato, fresh mozzarella di bufala, sweet basil and a finish of extra-virgin olive oil.',
                'price': '13.00',
                'is_popular': True,
                'is_vegetarian': True,
                'prep_time': 20,
            },
            {
                'name': 'Pepperoni Feast',
                'description': 'A generous layer of spicy pepperoni over rich tomato sauce and a melted mozzarella-provolone blend.',
                'price': '15.50',
                'is_popular': True,
                'is_vegetarian': False,
                'prep_time': 22,
            },
            {
                'name': 'Truffle Mushroom',
                'description': 'Wild mushrooms, fontina cheese, fresh thyme, and a generous drizzle of black truffle oil.',
                'price': '17.00',
                'is_popular': False,
                'is_vegetarian': True,
                'prep_time': 22,
            },
        ]
    },
    {
        'category': ('Pasta', '🍝'),
        'items': [
            {
                'name': 'Spaghetti Carbonara',
                'description': 'Classic Roman carbonara with guanciale, eggs, Pecorino Romano and a crack of black pepper.',
                'price': '16.00',
                'is_popular': True,
                'is_vegetarian': False,
                'prep_time': 18,
            },
            {
                'name': 'Penne Arrabbiata',
                'description': 'Penne in a fiery tomato sauce with garlic, red chillies and finished with fresh parsley.',
                'price': '12.50',
                'is_popular': False,
                'is_vegetarian': True,
                'prep_time': 15,
            },
        ]
    },
    {
        'category': ('Desserts', '🍰'),
        'items': [
            {
                'name': 'Warm Chocolate Lava Cake',
                'description': 'Decadent dark chocolate cake with a molten centre, served with a scoop of vanilla bean ice cream.',
                'price': '8.50',
                'is_popular': True,
                'is_vegetarian': True,
                'prep_time': 12,
            },
            {
                'name': 'Tiramisu',
                'description': 'Traditional Italian tiramisu layered with mascarpone cream, espresso-soaked savoiardi and cocoa.',
                'price': '7.50',
                'is_popular': True,
                'is_vegetarian': True,
                'prep_time': 5,
            },
        ]
    },
    {
        'category': ('Drinks', '🥤'),
        'items': [
            {
                'name': 'Fresh Lemonade',
                'description': 'Hand-squeezed lemonade with a hint of mint and a splash of sparkling water.',
                'price': '4.50',
                'is_popular': False,
                'is_vegetarian': True,
                'prep_time': 5,
            },
            {
                'name': 'Mango Lassi',
                'description': 'Creamy blended mango, yoghurt and a touch of cardamom — cool and refreshing.',
                'price': '5.50',
                'is_popular': True,
                'is_vegetarian': True,
                'prep_time': 5,
            },
        ]
    },
]


class Command(BaseCommand):
    help = 'Seed the database with sample categories, menu items, and a demo admin user'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱  Seeding database...')

        # Create superuser if it doesn't exist
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write(self.style.SUCCESS('  ✓ Admin user created (admin / admin123)'))

        # Create demo user
        if not User.objects.filter(username='demo').exists():
            User.objects.create_user('demo', 'demo@example.com', 'demo123')
            self.stdout.write(self.style.SUCCESS('  ✓ Demo user created (demo / demo123)'))

        for group in SAMPLE_DATA:
            cat_name, cat_icon = group['category']
            category, _ = Category.objects.get_or_create(name=cat_name, defaults={'icon': cat_icon})
            for item_data in group['items']:
                MenuItem.objects.get_or_create(
                    name=item_data['name'],
                    defaults={
                        'category': category,
                        'description': item_data['description'],
                        'price': item_data['price'],
                        'is_popular': item_data['is_popular'],
                        'is_vegetarian': item_data['is_vegetarian'],
                        'prep_time': item_data['prep_time'],
                    }
                )
            self.stdout.write(f'  ✓ Category "{cat_name}" populated')

        self.stdout.write(self.style.SUCCESS('\n✅  Database seeded successfully!'))
