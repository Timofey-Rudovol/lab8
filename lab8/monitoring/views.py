from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView, View

from .forms import SensorReadingForm, SignUpForm
from .mixins import GroupRequiredMixin
from .models import Machine, Profile, SensorReading


def dashboard(request):
    machines = Machine.objects.select_related('machine_type', 'workshop').count()
    readings = SensorReading.objects.count()
    return render(request, 'dashboard.html', {'machines_count': machines, 'readings_count': readings})


class SignUpView(View):
    template_name = 'registration/signup.html'
    form_class = SignUpForm

    def get(self, request):
        return render(request, self.template_name, {'form': self.form_class()})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Аккаунт создан. Вам присвоена роль "Оператор".')
            return HttpResponseRedirect(reverse_lazy('dashboard'))
        return render(request, self.template_name, {'form': form})


class ReadingListView(GroupRequiredMixin, ListView):
    model = SensorReading
    template_name = 'readings/list.html'
    context_object_name = 'readings'
    allowed_groups = ('operator', 'engineer', 'manager')
    paginate_by = 10

    def get_queryset(self):
        qs = SensorReading.objects.select_related('machine', 'machine__workshop', 'machine__machine_type')
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(
                Q(reading_number__icontains=q)
                | Q(machine__inventory_number__icontains=q)
                | Q(machine__name__icontains=q)
            )
        return qs


class ReadingDetailView(GroupRequiredMixin, DetailView):
    model = SensorReading
    template_name = 'readings/detail.html'
    context_object_name = 'reading'
    allowed_groups = ('operator', 'engineer', 'manager')


class ReadingCreateView(GroupRequiredMixin, CreateView):
    model = SensorReading
    form_class = SensorReadingForm
    template_name = 'readings/form.html'
    allowed_groups = ('operator', 'engineer', 'manager')

    def form_valid(self, form):
        messages.success(self.request, 'Показание добавлено.')
        return super().form_valid(form)


class ReadingUpdateView(GroupRequiredMixin, UpdateView):
    model = SensorReading
    form_class = SensorReadingForm
    template_name = 'readings/form.html'
    allowed_groups = ('engineer', 'manager')

    def form_valid(self, form):
        messages.success(self.request, 'Показание обновлено.')
        return super().form_valid(form)


class ReadingDeleteView(GroupRequiredMixin, DeleteView):
    model = SensorReading
    template_name = 'readings/confirm_delete.html'
    success_url = reverse_lazy('reading_list')
    allowed_groups = ('engineer', 'manager')

    def form_valid(self, form):
        messages.success(self.request, 'Показание удалено.')
        return super().form_valid(form)
