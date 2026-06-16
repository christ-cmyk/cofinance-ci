from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django import forms
from django.shortcuts import redirect, render
from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.generic import FormView, TemplateView

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=True)
    region = forms.CharField(max_length=100, required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone', 'region', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.phone = self.cleaned_data['phone']
        user.region = self.cleaned_data['region']
        user.role = 'CLIENT'
        if commit:
            user.save()
        return user


@method_decorator(csrf_exempt, name='dispatch')
class LoginWebView(View):
    template_name = 'auth/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return self._redirect_by_role(request.user)
        return render(request, self.template_name)

    def post(self, request):
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()

        try:
            user_obj = User.objects.get(email=email)
            user = authenticate(request, username=user_obj.username, password=password)
        except User.DoesNotExist:
            user = None

        if user is not None:
            login(request, user)
            return self._redirect_by_role(user)

        return render(request, self.template_name, {
            'error': 'Email ou mot de passe incorrect',
        })

    def _redirect_by_role(self, user):
        if user.role == 'ADMIN':
            return redirect('/admin-panel/dashboard/')
        elif user.role == 'AGENT':
            return redirect('/agent/dashboard/')
        else:
            return redirect('/client/dashboard/')


class RegisterWebView(View):
    form_class = RegisterForm
    template_name = 'auth/register.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('/')
        return render(request, self.template_name, {'form': self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/client/dashboard/')
        return render(request, self.template_name, {'form': form})


class LogoutWebView(View):
    def get(self, request):
        logout(request)
        return redirect('/login/')

    def post(self, request):
        logout(request)
        return redirect('/login/')


REGIONS = [
    'Abidjan', 'Bas-Sassandra', 'Comoé', 'Denguélé', 'Gôh-Djiboua',
    'Lacs', 'Lagunes', 'Montagnes', 'Sassandra-Marahoué', 'Savanes',
    'Vallée du Bandama', 'Woroba', 'Yamoussoukro', 'Zanzan',
]


class ProfileWebView(LoginRequiredMixin, View):
    template_name = 'auth/profile.html'

    def get(self, request):
        return render(request, self.template_name, {
            'active_tab': 'profile', 'regions': REGIONS,
        })

    def post(self, request):
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.phone = request.POST.get('phone', user.phone)
        user.region = request.POST.get('region', user.region)
        if request.FILES.get('avatar'):
            user.avatar = request.FILES['avatar']
        user.save()
        return redirect('client-profile')
