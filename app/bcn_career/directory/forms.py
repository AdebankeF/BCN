import re

from django import forms

from core.models import NOT_COMPANY_SITES, _is_listed, clean_domain

from .models import AREAS, PROVINCES

# Text fields hold plain words only: no links, web or email addresses, and no markup, so nothing a
# visitor types can point members somewhere or be read as instructions (same guard as outreach).
LINKISH = re.compile(r'https?:|www\.|://|@|<|>|\.(com|ca|net|org|io|co)\b', re.I)


def _plain(value, label):
    value = ' '.join((value or '').split())
    if LINKISH.search(value):
        raise forms.ValidationError(f'Leave links, web addresses and email addresses out of the {label}.')
    return value


class SuggestCompanyForm(forms.Form):
    name = forms.CharField(label='Company name', min_length=2, max_length=120)
    website = forms.URLField(label='Company website', max_length=300, assume_scheme='https')
    city = forms.CharField(label='City or town', min_length=2, max_length=80)
    province = forms.ChoiceField(label='Province or territory', choices=[('', 'Choose one')] + PROVINCES)
    areas = forms.MultipleChoiceField(label='Kinds of work they hire for', choices=AREAS, required=False,
                                      widget=forms.CheckboxSelectMultiple)
    note = forms.CharField(label='Anything BCN should know', max_length=300, required=False, widget=forms.Textarea)
    # Honeypot: hidden from people, filled in by bots
    fax = forms.CharField(required=False)

    def clean_name(self):
        return _plain(self.cleaned_data['name'], 'company name')

    def clean_city(self):
        return _plain(self.cleaned_data['city'], 'city')

    def clean_note(self):
        return _plain(self.cleaned_data['note'], 'note')

    def clean_website(self):
        url = self.cleaned_data['website'].strip()
        if not url.lower().startswith(('https://', 'http://')):
            raise forms.ValidationError('Enter a web address that starts with https://')
        site = clean_domain(url)
        if not site or '.' not in site or _is_listed(site, NOT_COMPANY_SITES):
            raise forms.ValidationError("Enter the company's own website, not a social page or job board.")
        return url

    def is_bot(self):
        return bool(self.data.get('fax'))
