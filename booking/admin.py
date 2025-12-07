from django.contrib import admin
from .models import Hotel, Room, RoomType, Booking, Review

@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
	list_display = ['name', 'city', 'country', 'rating', 'created_at']
	list_filter = ['city', 'country']
	search_fields = ['name', 'city', 'country']


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
	list_display = ['name', 'max_occupancy', 'base_price']
	search_fields = ['name']




@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
	list_display = ['hotel', 'room_number', 'room_type', 'price_per_night', 'is_available']
	list_filter = ['hotel', 'room_type', 'is_available']
	search_fields = ['room_number', 'hotel__name']



@admin.register(Guest)
class GuessAdmin(admin.ModelAdmin):
	list_display = ['first_name', 'last_name', 'email', 'phone', 'created_at']
	search_fields = ['first_name', 'last_name', 'email']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
	list_display = ['booking_number', 'guest', 'room', 'check_in_date', 'check_out_date', 'status', 'total_price']
	list_filter = ['status', 'check_in_date', 'check_out_date']
	search_fields = ['booking_number', 'guest__first_name', 'guest__last_name', 'room__room_number']
	readonly_fields = ['booking_number', 'total_price', 'created_at', 'updated_at']



@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
	list_display = ['hotel', 'guest', 'rating', 'created_at']
	list_filter = ['rating', 'created_at']
	search_fields = ['hotel__name', 'guest__first_name']