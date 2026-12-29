from django.conf import settings
from django.contrib.auth.views import LoginView, LogoutView
from django.core.mail import send_mail
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import UserRegisterForm, UserLoginForm
from .models import User

class RegisterView(CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')

    def form_valid(self, form):
        user = form.save()
        # Отправка приветственного письма
        send_mail(
            subject='Добро пожаловать на наш сайт!',
            message=f'Здравствуйте, {user.email}! Спасибо за регистрацию в нашем сервисе.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=False,
        )
        return super().form_valid(form)

class CustomLoginView(LoginView):
    form_class = UserLoginForm
    template_name = 'users/login.html'
