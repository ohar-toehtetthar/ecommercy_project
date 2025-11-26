from django.core.management.base import BaseCommand
from shop.models import Category, Product
import os
from django.core.files import File

class Command(BaseCommand):
    help = 'Load demo categories and products'

    def handle(self, *args, **kwargs):
        categories = ['Electronics', 'Clothing', 'Books']
        for cat in categories:
            Category.objects.get_or_create(name=cat)

        demo_products = [
            {'name': 'Smartphone', 'category': 'Electronics', 'price': 499, 'description': 'High-quality smartphone', 'image': 'product1.jpg'},
            {'name': 'Laptop', 'category': 'Electronics', 'price': 899, 'description': 'Powerful laptop', 'image': 'product2.jpg'},
            {'name': 'T-shirt', 'category': 'Clothing', 'price': 29, 'description': 'Comfortable cotton T-shirt', 'image': 'product3.jpg'},
        ]

        media_path = os.path.join(os.getcwd(), 'media', 'products')

        for p in demo_products:
            category = Category.objects.get(name=p['category'])
            product, created = Product.objects.get_or_create(
                name=p['name'],
                category=category,
                price=p['price'],
                description=p['description']
            )
            if created:
                image_path = os.path.join(media_path, p['image'])
                if os.path.exists(image_path):
                    with open(image_path, 'rb') as f:
                        product.image.save(p['image'], File(f), save=True)

        self.stdout.write(self.style.SUCCESS('Demo categories and products loaded!'))
