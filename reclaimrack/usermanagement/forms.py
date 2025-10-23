from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Register

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = Register
        fields = ['username', 'email', 'password1', 'password2']

class LoginForm(forms.Form):
    username = forms.CharField(label='Username', max_length=150)
    password = forms.CharField(label='Password', widget=forms.PasswordInput)


from django import forms
from .models import Product

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'picture', 'original_price', 'current_rate', 'lifespan', 'rating', 'category']


from django import forms
from .models import Product, Order, Category

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['quantity']



class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }
from django import forms
from .models import Feedback

class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['message', 'rating']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write your feedback here...'}),
            'rating': forms.NumberInput(attrs={
                'type': 'number',
                'min': 1,
                'max': 5,
                'step': 1
            }),
        }
        labels = {
            'message': 'Feedback',
            'rating': 'Rating (1-5 stars)',
        }



from django import forms
from .models import Advertisement

class AdvertisementForm(forms.ModelForm):
    class Meta:
        model = Advertisement
        fields = ['title', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Advertisement Title'}),
        }
