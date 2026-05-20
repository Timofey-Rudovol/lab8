from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class GroupRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    allowed_groups = ()

    def test_func(self):
        user = self.request.user
        if user.is_superuser:
            return True
        if not self.allowed_groups:
            return False
        return user.groups.filter(name__in=self.allowed_groups).exists()
