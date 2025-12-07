from django.urls import path
form . import views 

urlpatterns = [
	path('', views.home, name='home'),
	path('hotels', views.hotel_list, name='hotel_list'),
	path('hotels/<int:pk>/', views.hotel_detail, name='hotel_detail'),
	path('book/<int:room_id>/', views.book_room, name='book_room'),
	path('bookings/<int:room_id>/', views.booking_detail, name='booking_detail'),
	path('my-bookings/', views.my_bookings, name='my_bookings'),
	path('bookings/<int:pk>/cancel/', views.cancel_booking, name='cancel_booking'),
	path('hotels/<int:hotel_id>/review/', views.add_review, name='add_review'),
	path('profile/edit/', views.edit_guest_profile, name='edit_guest_profile'),
	path('register/', views.register, name='register'),
]

