import random
from ecommerce.models import Order, OrderItem, Customer, Product

customers = list(Customer.objects.all())
products = list(Product.objects.all())

for i in range(30):
    customer = random.choice(customers)
    order = Order.objects.create(customer=customer)

    total = 0
    selected_products = random.sample(products, k=3)

    for product in selected_products:

        if product.stock <= 0:
            continue

        quantity = random.randint(1, min(2, product.stock))

        subtotal = product.price * quantity

        OrderItem.objects.create(
            order=order, product=product, quantity=quantity, subtotal=subtotal
        )

        product.stock = product.stock - quantity

        if product.stock < 0:
            product.stock = 0

        product.save()

        total += subtotal

    order.total_amount = total
    order.save()
