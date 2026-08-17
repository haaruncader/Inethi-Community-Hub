from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login
from django.contrib.auth.views import LoginView
from .forms import SignUpForm, LoginForm

# Create your views here.
def landing_page(request):
    return render(request, 'index.html')

def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        print('Form errors', form.errors)
        if form.is_valid():
            user = form.save()
            print('user', user.email)
            auth_login(request, user)
            return redirect('landing')
        
    else:
        form = SignUpForm()

    return render(request, 'signup.html', {'form': form})

class EmailLoginView(LoginView):
    template_name= 'login.html'
    authentication_form= LoginForm
            
