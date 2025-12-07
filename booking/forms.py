from django import forms
from django.contrib.auth.forms import UserCreationForm 
from django.contrib.auth.models import User
from .models import Booking, Review, Guest, Hotel
from datetime import date


class UserRegisterForm(UserCreationForm):
	email = forms.EmailField(required=True)
	first_name = forms.CharField(max_length=30)
	last_name = forms.CharField(max_length=30)

	class Meta:
		model = User 
		fields = ['username', 'email', 'first_name', 'last_name', 'password1', 'password2']




class GuessForm(forms.ModelForm):
	class Meta:
		model = Guest 
		fields = ['first_name', 'last_name', 'email', 'phone', 'address']
		weights = {
			'first_name': forms.TextInput(attrs={'class': 'form-control'}),
			'last_name': forms.TextInput(attrs={'class': 'form-control'}),
			'email': forms.EmailInput(attrs={'class': 'form-control'}),
			'phone': forms.TextInput(attrs={'class': 'form-control'}),
			'address': forms.Textarea(attrs={'class': 'form-control'})
		}



class BookingForm(forms.ModelForm):
	check_in_date = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}), help_text="Select check-in date")


	check_out_date = forms.DateField(widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
	help_text="Select check-out date")


	class Meta:
		model = Booking 
		fields = ['check_in_date', 'check_out_date', 'number_of_guests', 'special_requests']
		widgets = {
			'number_of_guests': forms.NumberInput(attrs={'class': 'form-control'}),
			'special_requests': forms.Textarea(attrs={'class':'form-control'})
		}


	
	def clean(self):
		cleaned_data = super().clean()
		check_in = cleaned_data.get('check_in_date')
		check_out = cleaned_data.get('check_out_date')


		if check_in and check_out:
			if check_in < date.today():
				raise forms.ValidationError("Check-in date cannot be in the past")
			if check_out <= check_in:
				raise forms.ValidationError("Check-out date must be after check-in date")
			if (check_out - check_in).days > 30:
				raise forms.ValidationError("Maximum stay is 30 days")

			
		
		return cleaned_data





class ReviewForm(forms.ModelForm):
	class Meta:
		model = Review 
		fields = ['rating', 'comment']
		widgets = {
			'rating': forms.NumberInput(attrs={'class': 'form-control', 
			'min': 1,
			'max': 5,
			'type': 'range',
			'step': 1
			}),
			'comment': forms.Textarea(attrs={
				'class': 'form-control',
				'rows': 5,
				'placeholder': 'Share your experience...'
			})
		}



class HotelSearchForm(forms.Form):
	city = forms.CharField(
		max_length=100,
		required=False,
		widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
	)
	check_in = forms.DateField(
		required=False,
		widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
	)
	check_out = forms.DateField(
		required=False,
		widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
	)
	guests = forms.IntegerField(
		min_value=1,
		required=False,
		widget=forms.NumberInput(attrs={'class': 'form-control'})
	)