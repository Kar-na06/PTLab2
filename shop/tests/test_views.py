from django.test import TestCase, Client
from shop.views import PurchaseCreate
from shop.models import Product, Purchase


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

    def test_add_to_cart_returns_to_product_list(self):
        response = self.client.post(f'/cart/add/{self.wine.id}/')
        self.assertRedirects(response, '/')


class CheckoutViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.vodka = Product.objects.create(name="vodka", price=500)
        self.beer = Product.objects.create(name="beer", price=120)

    def test_checkout_buys_all_items_and_clears_cart(self):
        # two copies of vodka + one beer
        self.client.post(f'/cart/add/{self.vodka.id}/')
        self.client.post(f'/cart/add/{self.vodka.id}/')
        self.client.post(f'/cart/add/{self.beer.id}/')

        response = self.client.post('/cart/checkout/',
                                    {'person': 'Ivan', 'address': 'St.'})
        self.assertEqual(response.status_code, 200)

        # one Purchase line per distinct product, quantity preserved
        self.assertEqual(Purchase.objects.count(), 2)
        vodka_purchase = Purchase.objects.get(product=self.vodka)
        self.assertEqual(vodka_purchase.quantity, 2)
        self.assertEqual(vodka_purchase.person, 'Ivan')

        # cart is emptied after checkout
        cart_page = self.client.get('/cart/')
        self.assertEqual(cart_page.context['total_quantity'], 0)

    def test_checkout_get_shows_separate_form_page(self):
        self.client.post(f'/cart/add/{self.vodka.id}/')
        response = self.client.get('/cart/checkout/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shop/checkout_form.html')