from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import timedelta


class Hotel(models.Model):
	name = models.CharField(max_length=200)
	description = models.TextField()
	address = models.TextField()
	city = models.CharField(max_length=100)
	country = models.CharField(max_length=100)
	phone = models.CharField(max_length=20)
	email = models.EmailField()
	image = models.ImageField(upload_to='hotels/', blank=True, null=True)
	rating = models.DecimalField(max_digits=3, decimal_places=1, default=0.0, validators=[MinValueValidator(0.0), MaxValueValidator(5.0)])
	amenities = models.TextField(blank=True)
	created_at = models.DateTimeField(auto)


	class Meta:
		ordering = ['-rating', 'name']

	
	def __str__(self):
		return self.name
	
	def get_absolute_url(self):
		return reverse('hotel_detail', kwargs={'pk': self.pk})

	
	def get_amenities_list(self):
		return [a.strip() for a in self.amenities.split(',') if a.strip()]




class RoomType(models.Model):
	name = models.CharField(max_length=100)
	description = models.TextField()
	max_occupancy = models.PositiveIntegerField()
	base_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.0)])


	def __str__(self):
		return self.name




class Room(models.Model):
	hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='rooms')
	room_number = models.CharField(max_length=10)
	room_type = models.ForeignKey(RoomType, on_delete=models.CASCADE, related_name='rooms')
	price_per_night = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.0)])
	image = models.ImageField(upload_to='rooms/', blank=True, null=True)
	is_available = models.BooleanField(default=True)
	amenities = models.TextField(blank=True)

	class Meta:
		unique_together = ['hotel', 'room_number']
		ordering = ['room_number']


	def __str__(self):
		return f"{self.hotel.name} - {self.room_number}"


	def is_available_for_dates(self, check_in, check_out):
		overlapping = Booking,objects.filter(room=self, status__in=['confirmed', 'checked_in'], check_in_date_lt=check_out, check_out_date_gt=check_in).exists()

		return not overlapping and self.is_available






class Guess(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='guests')
	first_name = models.CharField(max_length=100)
	last_name = models.CharField(max_length=100)
	email = models.EmailField()
	phone = models.CharField(max_length=20)
	address = models.TextField(blank=True)
	created_at = models.DateTimeField(auto_now_add=True)


	def __str__(self):
		return f"{self.first_name} {self.last_name}"

	
	def get_full_name(self):
		
	


class Booking(models.Model):
	STATUS_CHOICES = [
		('pending', 'Pending'),
		('confirmed', 'Confirmed'),
		('checked_in', 'Checked In'),
		('checkout', 'Checkout'),
		('cancelled', 'Cancelled')
	]

	booking_number = models.CharField(max_length=20, unique=True)
	guest = models.ForeignKey(Guess, on_delete=models.CASCADE, related_number='bookings')
	room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings')
	check_in_date = models.DateField()
	number_out_date = models.DateField()
	number_of_guests = models.PositiveIntegerField()
	total_price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(1)])
	status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
	created_at = models.DateTimeField(auto_now_add=True)
	updated_at = models.DateTimeField(auto_now=True)

	class Meta:
		ordering = ['-created_at']

	

	def __str__(self):
		return f"Booking {self.booking_number} - {self.guest.get_full_name()}"
	
	def get_absolute_url(self):
		return reverse('booking_detail', kwargs={'pk': self.pk})

	def get_number_of_nights(self):
		return (self.number_out_date - self.check_in_date).days
	

	def save(self, *args, **kwargs):
		if not self.booking_number:
			import uuid
		
		if not self.total_price:
			nights = self.get_number_of_nights()
			self.total_price = self.room.price_per_night * nights

		super().save(*args, **kwargs)




class Review(models.Model):
	hotel = models.ForeignKey(Hotel, on_delete=models.CASCADE, related_name='reviews')
	guest = models.ForeignKey(Guess, on_delete=models.CASCADE, related_name='reviews')
	booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='reviews')
	rating = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
	comment = models.TextField()
	created_at = models.DateTimeField(auto_now_add=True)


	class Meta:
		ordering = ['-created_at']
		unique_together = ['hotel', 'guest']


	def __str__(self):
		return f"Review by {self.guest.get_full_name()} for {self.hotel.name}"

	
	def save(self, *args, **kwargs):
		super().save(*args, **kwargs)

		reviews = Review.objects.filter(hotel=self.hotel)
		if reviews.exists():
			self.hotel.rating = sum(r.rating for r in reviews) /reviews.count()
			self.hotel.save()







