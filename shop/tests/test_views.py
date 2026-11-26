from django.test import TestCase, Client
from shop.views import PurchaseCreate
from shop.models import Product


class PurchaseCreateTestCase(TestCase):
    def setUp(self):
        self.client = Client()

    def test_webpage_accessibility(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)


class CartViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.wine = Product.objects.create(name="wine", price=100)

    def test_cart_page_accessible(self):
        response = self.client.get('/cart/')
        self.assertEqual(response.status_code, 200)

    def test_add_to_cart_increments_quantity(self):
        self.client.post(f'/cart/add/{self.wine.id}/')
        self.client.post(f'/cart/add/{self.wine.id}/')
        response = self.client.get('/cart/')
        self.assertEqual(response.context['total_quantity'], 2)

    def test_add_then_remove_clears_cart(self):
        self.client.post(f'/cart/add/{self.wine.id}/')
        self.client.post(f'/cart/remove/{self.wine.id}/')
        response = self.client.get('/cart/')
        self.assertEqual(response.context['total_quantity'], 0)