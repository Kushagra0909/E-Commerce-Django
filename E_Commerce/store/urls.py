from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [

    # Landing page
    path('', views.landing, name='landing'),  # Stylish landing page

    # Main / Product pages
    path('products/', views.product_list, name='product_list'),  # Main page
    path("product/<int:pk>/", views.product_detail, name="product_detail"),

    # Orders
    path('my_orders/', views.order_list, name='order_list'),
    path('my_orders/<int:pk>/', views.order_detail, name='order_detail'),

    # User Accounts
    path('signup/', views.signup, name='signup'),
    path("login/", auth_views.LoginView.as_view(), name='login'),
    path("logout/", auth_views.LogoutView.as_view(next_page='landing'), name="logout"),

    


    # Password management
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='registration/password_reset.html'), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),

    # Cart and Checkout
   path("cart/", views.view_cart, name="view_cart"),
   path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
   path("cart/update/<int:product_id>/<str:action>/", views.update_cart, name="update_cart"),
   path("checkout/", views.checkout, name="checkout"),
]

