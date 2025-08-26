import sys
from django.shortcuts import render, redirect
from django.views.generic import View, DetailView, UpdateView, DeleteView, TemplateView, CreateView
from .models import *
from .forms import *
from django.urls import reverse_lazy, reverse
from django.contrib.messages.views import SuccessMessageMixin
from django.contrib.auth.views import LoginView, PasswordChangeView, PasswordChangeDoneView, PasswordResetView
from django.contrib.auth import login
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils.translation import gettext_lazy as _
sys.path.append('/final/pipez/pipez')
from pipez import renderers


class HotelsIndex(View):
    template_name = 'app/index.html'
    context_object_name = 'hotels'

    def get(self, request):
        hotels = Hotels.objects.prefetch_related('hotelsimage_set').all()
        context = {
            'hotels': hotels,
        }
        return render(request, self.template_name, context)

    def post(self, request):

        def apply_price_filter(queryset, filtering):
            if not filtering or filtering=='Ценовые категории':
                return queryset
            match filtering:
                case "lt_500":
                    return queryset.filter(price_per_night__lt=500)
                case "gt_1500":
                    return queryset.filter(price_per_night__gt=1500)
                case _:
                    return queryset.filter(price_per_night__gte=500, price_per_night__lte=1500)

        def render_with_context(queryset):
            context = {
                'hotels': queryset.prefetch_related('hotelsimage_set').all(),
            }
            return render(request, self.template_name, context)
        
        params = [
                request.POST.get('animals'),
                request.POST.get('wi_fi'),
                request.POST.get('family'),
                request.POST.get('meals'),
                request.POST.get('spa'),
                request.POST.get('conference_room'),
                request.POST.get('parking')
            ]

        filters = Q()
        if request.POST.get('animals'):
            filters &= Q(is_animals=request.POST.get('animals'))

        if request.POST.get('wi_fi'):
            filters &= Q(free_wi_fi=request.POST.get('wi_fi'))

        if request.POST.get('family'):
            filters &= Q(family=request.POST.get('family'))

        if request.POST.get('meals'):
            filters &= Q(meals=request.POST.get('meals'))

        if request.POST.get('spa'):
            filters &= Q(spa=request.POST.get('spa'))

        if request.POST.get('conference_room'):
            filters &= Q(conference_room=request.POST.get('conference_room'))

        if request.POST.get('parking'):
            filters &= Q(parking=request.POST.get('parking'))
    
        name_search = request.POST.get('name_search')
        city_search = request.POST.get('city_search')
        filtering = request.POST.get('filtering')

        if name_search:
            hotels_qs = Hotels.objects.filter(title__icontains=name_search)
            return render_with_context(hotels_qs)

        if city_search:
            hotels_qs = Hotels.objects.filter(adress__icontains=city_search)
            
            if not any(params) and not filtering:
                return render_with_context(hotels_qs)

            if any(params):
                hotels_qs = hotels_qs.filter(filters)

            hotels_qs = apply_price_filter(hotels_qs, filtering)
            return render_with_context(hotels_qs)

        base_qs = Hotels.objects.all()

        if any(params):
            base_qs = base_qs.filter(filters)

        base_qs = apply_price_filter(base_qs, filtering)
        
        return render_with_context(base_qs)

    
class HotelDetail(UpdateView):
    model = Hotels
    template_name = 'app/detail.html'
    context_object_name = 'hotel'
    form_class = ReviewForm

    def form_valid(self, form):
        content = form.cleaned_data['content']
        review_rating = form.cleaned_data['review_rating']
        Review.objects.create(author = self.request.user, to_hotel= self.get_object(), content=content, review_rating=review_rating)
        hotel = Hotels.objects.get(pk=self.get_object().pk)
        reviews = list(Review.objects.filter(to_hotel=self.get_object().pk))
        arithmetic_mean = 0
        for i in reviews:
            arithmetic_mean += i.review_rating
        review_mean = round(arithmetic_mean/int(len(reviews)))
        hotel.rating = review_mean
        hotel.save()
        return redirect(reverse_lazy('detail', kwargs={'pk': self.get_object().pk }))

            
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        hotel = self.get_object()
        context['hotel_image'] = HotelsImage.objects.filter(belongs_to_hotel=hotel.pk)
        context['review_count'] = Review.objects.filter(to_hotel=hotel.pk).count()
        context['reviews'] = Review.objects.filter(to_hotel=hotel.pk)
        context['workers'] = hotel.worker.all()
        reservations = Reservation.objects.filter(hotel=hotel.pk)
        try:
            reservation_user = Reservation.objects.get(hotel=hotel.pk, person=self.request.user.pk)
            user_has_reservation = True
        except Reservation.DoesNotExist:
            reservation_user = None
            user_has_reservation = False

        if not reservations:
            context['slon'] = True
            return context

        if all([hotel.one_room == 0, hotel.double_room == 0, hotel.multi_room == 0]):
            context['empty'] = True
            return context

        if not user_has_reservation:
            context['kloun'] = True
            return context

        return context

    
@method_decorator(login_required, name="dispatch")
class ReviewDelete(DeleteView):
    model = Review
    template_name = 'app/del_comm.html'
    pk_url_kwarg = 'del_rev'

    def get_context_data(self, **kwargs):
        context = super(ReviewDelete, self).get_context_data(**kwargs)
        context['review'] = Review.objects.get(pk=self.get_object().pk)
        context['hotel'] = Hotels.objects.get(pk=self.kwargs['pk'])
        return context

    def get_success_url(self):
        return reverse('detail', kwargs={"pk": self.kwargs['pk']})

@method_decorator(login_required, name="dispatch")
class ReviewUpdate(UpdateView):
    model = Review
    template_name = 'app/update_comm.html'
    form_class = ReviewForm
    pk_url_kwarg = 'upd_rev'

    def form_valid(self, form):
        content = form.cleaned_data['content']
        review_rating = form.cleaned_data['review_rating']
        Review.objects.filter(pk=self.kwargs['upd_rev']).update(content=content, review_rating=review_rating)
        hotel = Hotels.objects.get(pk=self.kwargs['pk'])
        reviews = list(Review.objects.filter(to_hotel=self.kwargs['pk']))
        arithmetic_mean = 0
        for i in reviews:
            arithmetic_mean += i.review_rating
        review_mean = round(arithmetic_mean/int(len(reviews)))
        hotel.rating = review_mean
        hotel.save()
        return redirect(reverse('detail', kwargs={"pk": self.kwargs['pk']}))

    def get_context_data(self, **kwargs):
        context = super(ReviewUpdate, self).get_context_data(**kwargs)
        context['hotel'] = Hotels.objects.get(pk=self.kwargs['pk'])
        return context

@method_decorator(login_required, name="dispatch")
class ReservationCreate(CreateView):
    model = Reservation
    form_class = BookingForm
    template_name = 'app/booking.html'
    context_object_name = 'reserv'

    def form_valid(self, form):
        hotel = Hotels.objects.get(pk=self.kwargs['pk'])
        quantity_single_room = form.cleaned_data['quantity_single_room']
        quantity_double_room = form.cleaned_data['quantity_double_room']
        quantity_multi_room = form.cleaned_data['quantity_multi_room']
        if (hotel.one_room - quantity_single_room) >= 0 and (hotel.double_room - quantity_double_room) >= 0 and (hotel.multi_room - quantity_multi_room) >= 0:
            hotel.one_room -= quantity_single_room
            hotel.double_room -= quantity_double_room
            hotel.multi_room -= quantity_multi_room
            hotel.save()
            Reservation.objects.create(
                person=self.request.user,
                arrival_first_name=form.cleaned_data['arrival_first_name'],
                arrival_last_name = form.cleaned_data['arrival_last_name'], 
                hotel = hotel, 
                arrival_date = form.cleaned_data['arrival_date'], 
                date_of_dispatch= form.cleaned_data['date_of_dispatch'], 
                quantity_single_room = quantity_single_room, 
                quantity_double_room = quantity_double_room, 
                quantity_multi_room = quantity_multi_room)
            return redirect(reverse_lazy('detail', kwargs={'pk': hotel.pk }))
        return redirect(reverse_lazy('error_reservation', kwargs={'pk': hotel.pk}))

    def get_context_data(self, **kwargs):
        context = super(ReservationCreate, self).get_context_data(**kwargs)
        context['hotel'] = Hotels.objects.get(pk=self.kwargs['pk'])
        return context
    
    def get_initial(self):
        initial = super().get_initial()
        hotel = Hotels.objects.get(pk=self.kwargs['pk'])
        initial['quantity_single_room'] = hotel.one_room
        initial['quantity_double_room'] = hotel.double_room
        initial['quantity_multi_room'] = hotel.multi_room
        return initial

@method_decorator(login_required, name="dispatch")
class UserDetail(DetailView):
    model = User
    template_name = 'app/profile.html'
    context_object_name = 'profile'

    def get_context_data(self, **kwargs):
        context = super(UserDetail, self).get_context_data(**kwargs)
        context['reservation'] = Reservation.objects.filter(person=self.get_object().pk)
        return context

@method_decorator(login_required, name="dispatch")
class UserLogoutView(TemplateView):
    template_name = 'app/logout.html'

class UserLoginView(SuccessMessageMixin, LoginView):
    template_name = 'app/auth.html'
    form_class = UserLoginForm
    next_page = reverse_lazy('index')
    success_message = "ДОБРО ПОЖАЛОВАТЬ"

@method_decorator(login_required, name="dispatch")
class UserUpdateView(UpdateView):
    model = User
    template_name = 'app/update.html'
    form_class = UserUpdateForm

    def get_success_url(self):
        return reverse('profile', kwargs={"pk": self.kwargs['pk']})

@method_decorator(login_required, name="dispatch")  
class UserChangePassword(PasswordChangeView):
    form_class = UserChangePassword
    template_name = 'app/password_change.html'

    def get_success_url(self):
        return reverse('password_change_done', kwargs={"pk": self.kwargs['pk']})

@method_decorator(login_required, name="dispatch")
class UserChangePasswordDone(PasswordChangeDoneView):
    template_name = 'app/password_change_done.html'

class RegistrationView(CreateView):
    form_class = UserRegisterForm
    template_name = 'app/register.html'
    
    def form_valid(self, form):
        user = form.save(commit=False)
        user.save()
        login(self.request, user)
        return redirect(reverse('index'))

@method_decorator(login_required, name="dispatch")  
class ErrorView(TemplateView):
    template_name = 'app/quantity_error.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['hotel'] = self.kwargs['pk']
        return context

@login_required
def pdf_view(request, reserv_pk: int):
    reservation = Reservation.objects.get(pk=reserv_pk)
    context = {
        'reservato': reservation,
        'pdf_title': f'Фурри билетик номер: {reservation.pk}'
    }
    return renderers.html_to_pdf_response(request, 'app/pdfs/invoice.html', context)

class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'app/password_reset.html'
    email_template_name = 'app/password_reset_email.html'
    subject_template_name = 'app/password_reset_subject.txt'
    success_message = "Мы отправили тебе на почту письмецо с восстановлением пароля, " \
                      "Если существует аккаунт с введённым вами emal-ом, то вы быстро получите письмо." \
                      " Если вы нихера не получили, " \
                      "то пожалуйста проверьте совпадает ли вами введённая почта с той через которую вы регистрировались или проверти папку спам."
    success_url = reverse_lazy('index')
    

# Create your views here.
