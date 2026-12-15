from django import forms
from django.contrib import admin

from .models import Employee


class EmployeeAdminForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = "__all__"

    def clean_ec(self):
        ec = self.cleaned_data["ec"].strip()
        if Employee.objects.filter(ec__iexact=ec).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This EC number is already assigned to an employee.")
        return ec

    def clean_user(self):
        user = self.cleaned_data["user"]
        if not user.email:
            raise forms.ValidationError("Add a university email address to this user first.")
        others = Employee.objects.filter(user__email__iexact=user.email).exclude(pk=self.instance.pk)
        if others.exists():
            raise forms.ValidationError("This email is already assigned to another employee.")
        return user


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    form = EmployeeAdminForm
    list_display = ("user", "ec", "job_post", "organization")
    list_select_related = ("user", "organization")
    list_filter = ("job_post", "organization")
    search_fields = ("user__email", "user__first_name", "user__last_name", "ec")
