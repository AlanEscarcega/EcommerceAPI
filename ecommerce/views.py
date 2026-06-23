from rest_framework import viewsets
from .models import Customer, Product, Order, OrderItem
from .serializers import (
    CustomerSerializer,
    ProductSerializer,
    OrderSerializer,
    OrderItemSerializer,
)
from django.db.models import Sum
from rest_framework.decorators import action
from rest_framework.response import Response


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    search_fields = ["name"]
    ordering_fields = ["price", "stock", "name"]

    @action(detail=False, methods=["get"])
    def by_category(self, request):
        category = request.query_params.get("category")
        products = self.queryset.filter(category=category)
        serializer = self.serializer_class(products, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        products = self.queryset.filter(stock__lt=10)
        serializer = self.serializer_class(products, many=True)
        return Response(serializer.data)


class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer

    @action(detail=False, methods=["get"])
    def date_range(self, request):
        start = request.query_params.get("start")
        end = request.query_params.get("end")

        orders = self.queryset.filter(order_date__range=[start, end])
        serializer = self.serializer_class(orders, many=True)
        return Response(serializer.data)


class OrderItemViewSet(viewsets.ModelViewSet):
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer


class StatsViewSet(viewsets.ViewSet):

    @action(detail=False, methods=["get"])
    def top_products(self, request):
        data = (
            OrderItem.objects.values("product__name")
            .annotate(total_sold=Sum("quantity"))
            .order_by("-total_sold")[:5]
        )

        return Response(data)

    @action(detail=False, methods=["get"])
    def sales_by_category(self, request):
        data = (
            OrderItem.objects.values("product__category")
            .annotate(total=Sum("subtotal"))
            .order_by("-total")
        )

        return Response(data)
