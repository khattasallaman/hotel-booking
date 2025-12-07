from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.decorators import login_required
from django.contrib.auth import login 
from django.contrib import messages 
from django.db.models import Q, Count, Avg
from django.core.paginator import Paginator
from datetime import date, timedelta
from .models import Hotel, Room, Booking, Review, Guest, Review, RoomType
from .forms import UserRegisterForm, GuessForm, BookingForm, ReviewForm, HotelSearchForm 


def home(request):
	form = HotelSearchForm(request.GET)
	hotels = Hotel.objects.all()


	if form.is_valid():
		city = form.cleaned_data.get('city')
		check_in = form.cleaned_data.get('check_in')
		check_out = form.cleaned_data.get('check_out')
		guests = form.cleaned_data.get('guests')


		if city:
			hotels = hotels.filter(city__icontains=city)


		
		if check_in and check_out:
			available_rooms = Room.objects.filter(is_available=True).exclude(
				bookings__check_in_date__lte=check_out,
				bookings__check_out_date__gte=check_in,
				bookings__status__in=['confirmed', 'checked_in']
			)

			if guests:
				available_rooms = available_rooms.filter(room_type__max_occupancy__gte=guests)
			
			hotel_ids = available_rooms.values_list(
				'hotel_id', flat=True
			).distinct()
			hotels = hotels.filter(id__in=hotel__ids)

	featured_hotels = Hotel.objects.order_by('-rating')[:6]


	context = {
		'form': form,
		'hotels': hotels,
		'featured_hotels': featured_hotels
	}
	return render(request, 'booking/home.html', context)





def hotel_list(request):
	hotels = Hotel.objects.annotate(
		rooms_count=Count('rooms'),
		reviews_count=Count('reviews')
	).order_by('-rating')

	paginator = Paginator(hotels, 12)
	page_number = request.GET.get('page')
	page_obj = paginator.get_page(page_number)

	return render(request, 'booking/hotel_list.html', {'page_obj': page_obj})



def hotel_detail(request, pk):
	hotel = get_object_or_404(Hotel, pk=pk)
	rooms = hotel.rooms.filter(is_available=True)


	check_in = request.GET.get('check_in')
	check_out = request.GET.get('check_out')
	guests = request.GET.get('guests', 1, type=int)

	if check_in and check_out:
		try:
			check_in_date = date.formisoformat(check_in)
			check_out_date = date.formisoformat(check_out)


			available_rooms = []
			for room in rooms:
				if room.is_available_for_dates(check_in_date, check_out_date):
					if room.room_type.max_occupancy >= guests:
						available_rooms.append(room)
			
			rooms = available_rooms

			request.session['check_in'] = check_in
			request.session['check_out'] = check_out
			request.session['guests'] = guests

		
		except ValueError:
			messages.error(request, "Invalid date format")

	reviews = hotel.reviews.all()[:5]


	context = {
		'hotel': hotel,
		'rooms': rooms,
		'reviews': reviews,
		'check_in': check_in,
		'check_out': check_out,
		'guests': guests
	}

	return render(request, 'booking/hotel_detail.html', context)




@login_required
def book_room(request, room_id):
	room = get_object_or_404(Room, pk=room_id)

	check_in = request.session.get('check_in')
	check_out = request.session.get('check_out')
	guests = request.session.get('guests', 1)

	guest, created = Guest.objects.get_or_create(user=request.user, defaults={
		'first_name': request.user.first_name or '',
		'last_name': request.user.last_name or '',
		'email': request.user.email or ''
	})

	if request.method == 'POST':
		form = BookingForm(request.POST)
		if form.is_valid():
			check_in_date = form.cleaned_data['check_in_date']
			check_out_date = form.cleaned_data['check_out_date']

			if not room.is_available_for_dates(check_in_date, check_out_date):
				messages.error(request, "Room is not available for the selected dates")
				return redirect('hotel_detail', pk=room.hotel.pk)

				booking = form.save(commit=False)
				booking.room = room 
				booking.guest = guest 
				booking.number_of_guests = form.cleaned_data['number_of_guests']
				booking.status = 'confirmed'
				booking.save()

				messages.success(request, "Room booked successfully")
				return redirect('booking_detail', pk=booking.pk)
			
			else:
				initial_data = {}
				if check_in:
					initial_data['check_in_date'] = check_in 
				if check_out:
					initial_data['check_out_date'] = check_out 
				if guests:
					initial_data['number_of_guests'] = guests

				
				form = BookingForm(initial=initial_data)

			
			nights = 0
			total_price = 0
			if form.is_valid() or (check_in and check_out):
				try:
					check_in_date = date.formisoformat(check_in) if check_in else form.cleaned_data.get('check_in_date')
					check_out_date = date.formisoformat(check_out) if check_out else form.cleaned_data.get('check_out_date')

					if check_in_date and check_out_date:
						nights = (check_out_date - check_in_date).days
						total_price = room.price_per_night * nights

				except:
					pass

			context = {
				'form': form,
				'room': room,
				'guest': guest,
				'nights': nights,
				'total_price': total_price
			}
			return render(request, 'booking/book_room.html', context)




@login_required 
def booking_detail(request, pk):
	booking = get_object_or_404(Booking, pk=pk)
	if booking.guest.user != request.user:
		messages.error(request, "You do not have permission to view this booking.")
		return redirect('my_bookings')

	return render(request, 'booking/booking_detail.html', {'booking': booking})



@login_required
def my_bookings(request):
	guest = Guest.objects.filter(user=request.user).first()
	bookings = []


	if guest:
		bookings = Booking.objects.filter(guest=guest).order_by('-created_at')

	return render(request, 'booking/my_bookings.html', {'bookings': bookings})




@login_required
def cancel_booking(request, pk):
	booking = get_object_or_404(Booking, pk=pk)

	if booking.guest.user != request.user:
		messages.error(request, "You do not have permission to access this booking.")
		return redirect('my_bookings')
	
	if booking.status in ['checked_out', 'cancelled']:
		messages.error(request, "Cannot cancel this booking.")
		return redirect('booking_detail', pk=booking.pk)

	
	if request.method == 'POST':
		booking.status = 'cancelled'
		booking.save()
		messages.success(request, "Booking cancelled successfully.")
		return redirect('my_bookings')
	
	return render(request, 'booking/confirm_cancel.html', {'booking': booking})




@login_required
def add_review(request, hotel_id):
	hotel = get_object_or_404(Hotel, pk=hotel_id)
	guest = Guest.objects.filter(user=request.user).first()

	if not guest:
		messages.error(request, "Please complete your guest profile first.")
		return redirect('edit_guest_profile')

	
	has_booking = Booking.objects.filter(guest=guest, room__hotel=hotel, status__in=['checked_out']).exists()


	if not has_booking:
		messages.error(request, "You have already reviewed this hotel.")
		return redirect('hotel_detail', pk=hotel.pk)


		if request.method == 'POST':
			form = ReviewForm(request.POST)
			if form.is_valid():
				review = form.save(commit=False)
				review.hotel = hotel
				review.guest = guest
				review.save()
				messages.success(request, "Review added successfully.")
				return redirect('hotel_detail', pk=hotel.pk)
			else:
				form = ReviewForm()

			
			return render(request, 'booking/add_review.html', {'form': form, 'hotel': hotel})




@login_required
def edit_guest_profile(request):
	guest, created = Guest.objects.get_or_create(user=request.user, defaults={
		'first_name': request.user.first_name or '',
		'last_name': request.user.last_name or '',
		'email': request.user.email or ''
	})

	if request.method == 'POST':
		form = GuessForm(request.POST, instance=guest)
		if form.is_valid():
			form.save()
			messages.success(request, "Profile updated successfully.")
			return redirect('my_bookings')
		else:
			form = GuessForm(instance=guest)

		
		return render(request, 'booking/edit_guest_profile.html', {'form': form})





def register(request):
	if request.user.is_authenticated:
		return redirect('home')

	if request.method == 'POST':
		form = UserRegisterForm(request.POST)
		if form.is_valid():
			user = form.save()
			Guess.objects.create(
				user=user,
				first_name=form.cleaned_data['first_name'],
				last_name=form.cleaned_data['last_name'],
				email=user.email
			)

			messages.success(request, "Account created successfully! Please log in.")
			return redirect('login')
		else:
			form = UserRegisterForm()

		return render(request, 'booking/register.html', {'form': form})
		
