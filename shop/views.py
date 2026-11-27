from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.views.generic.edit import CreateView
from django.views.decorators.http import require_POST

from .models import Product, Purchase, Cart, CartItem


def index(request):
    products = Product.objects.all()
    context = {'products': products}
    return render(request, 'shop/index.html', context)


class PurchaseCreate(CreateView):
    model = Purchase
    fields = ['product', 'person', 'address']

    def form_valid(self, form):
        self.object = form.save()
        return HttpResponse(f'Спасибо за покупку, {self.object.person}!')


def get_cart(request):
    cart_id = request.session.get('cart_id')
    cart = Cart.objects.filter(pk=cart_id).first() if cart_id else None
    if cart is None:
        cart = Cart.objects.create()
        request.session['cart_id'] = cart.id
    return cart


def cart_detail(request):
    cart = get_cart(request)
    items = cart.items.select_related('product').all()
    context = {
        'cart': cart,
        'items': items,
        'total_quantity': cart.total_quantity,
        'total_price': cart.total_price,
    }
    return render(request, 'shop/cart.html', context)


@require_POST
def add_to_cart(request, product_id):
    cart = get_cart(request)
    product = get_object_or_404(Product, pk=product_id)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save()
    return redirect('index')


@require_POST
def remove_from_cart(request, product_id):
    cart = get_cart(request)
    CartItem.objects.filter(cart=cart, product_id=product_id).delete()
    return redirect('cart')


def checkout(request):
    cart = get_cart(request)
    if request.method == "POST":
        person = request.POST.get('person', '').strip()
        address = request.POST.get('address', '').strip()
        total = cart.total_quantity
        for item in cart.items.select_related('product').all():
            Purchase.objects.create(product=item.product, person=person,
                                    address=address, quantity=item.quantity)
        cart.items.all().delete()
        context = {'person': person, 'total': total}
        return render(request, 'shop/checkout.html', context)

    context = {
        'items': cart.items.select_related('product').all(),
        'total_quantity': cart.total_quantity,
        'total_price': cart.total_price,
    }
    return render(request, 'shop/checkout_form.html', context)
