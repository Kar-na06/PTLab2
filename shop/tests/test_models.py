from django.test import TestCase
from django.db import IntegrityError
from shop.models import Product, Purchase, Cart, CartItem
from datetime import datetime

class ProductTestCase(TestCase):
    def setUp(self):
        Product.objects.create(name="book", price="740")
        Product.objects.create(name="pencil", price="50")

    def test_correctness_types(self):                   
        self.assertIsInstance(Product.objects.get(name="book").name, str)
        self.assertIsInstance(Product.objects.get(name="book").price, int)
        self.assertIsInstance(Product.objects.get(name="pencil").name, str)
        self.assertIsInstance(Product.objects.get(name="pencil").price, int)        

    def test_correctness_data(self):
        self.assertTrue(Product.objects.get(name="book").price == 740)
        self.assertTrue(Product.objects.get(name="pencil").price == 50)


class PurchaseTestCase(TestCase):
    def setUp(self):
        self.product_book = Product.objects.create(name="book", price="740")
        self.datetime = datetime.now()
        Purchase.objects.create(product=self.product_book,
                                person="Ivanov",
                                address="Svetlaya St.")

    def test_correctness_types(self):
        self.assertIsInstance(Purchase.objects.get(product=self.product_book).person, str)
        self.assertIsInstance(Purchase.objects.get(product=self.product_book).address, str)
        self.assertIsInstance(Purchase.objects.get(product=self.product_book).date, datetime)

    def test_correctness_data(self):
        self.assertTrue(Purchase.objects.get(product=self.product_book).person == "Ivanov")
        self.assertTrue(Purchase.objects.get(product=self.product_book).address == "Svetlaya St.")
        self.assertTrue(Purchase.objects.get(product=self.product_book).date.replace(microsecond=0) == \
            self.datetime.replace(microsecond=0))


class CartTestCase(TestCase):
    def setUp(self):
        self.wine = Product.objects.create(name="wine", price=100)
        self.beer = Product.objects.create(name="beer", price=50)
        self.cart = Cart.objects.create()

    def test_cart_can_hold_several_copies_of_one_product(self):
        CartItem.objects.create(cart=self.cart, product=self.wine, quantity=3)
        self.assertEqual(self.cart.total_quantity, 3)

    def test_total_quantity_and_price(self):
        CartItem.objects.create(cart=self.cart, product=self.wine, quantity=2)
        CartItem.objects.create(cart=self.cart, product=self.beer, quantity=1)
        self.assertEqual(self.cart.total_quantity, 3)
        self.assertEqual(self.cart.total_price, 2 * 100 + 1 * 50)

    def test_one_line_per_product_in_cart(self):
        CartItem.objects.create(cart=self.cart, product=self.wine, quantity=1)
        with self.assertRaises(IntegrityError):
            CartItem.objects.create(cart=self.cart, product=self.wine,
                                    quantity=5)