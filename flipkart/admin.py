from django.contrib import admin
from .models import Category
from .models import Product
from .models import Address
from .models import Cart
from .models import CartItem
from .models import Wishlist
from .models import Order
from .models import OrderItem
from .models import Payment

# Register your models here.
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Address)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Wishlist)
admin.site.register(Order)
admin.site.register(OrderItem)
admin.site.register(Payment)