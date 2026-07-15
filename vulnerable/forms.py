# -*- coding: utf-8 -*-
from django import forms
from django.contrib.auth.models import User


class RegisterForm(forms.ModelForm):
    class Meta:
        model = User
######vuln: Mass Assignment Attack
######ref: https://github.com/nVisium/django.nV
######ref: https://coffeeonthekeyboard.com/mass-assignment-security-part-10-855/
######ref: https://www.owasp.org/index.php/Mass_Assignment_Cheat_Sheet
######ref: https://dashdrum.com/blog/2013/05/mass-assignment-vulnerability/
        exclude = ['first_name','last_name','groups', 'user_permissions', 'last_login', 'date_joined', 'is_active']
    def save(self, commit=True):
        user = super(RegisterForm, self).save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user



