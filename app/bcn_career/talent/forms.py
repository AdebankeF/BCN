from django import forms

from .models import TalentProfile

REQUIRED_TO_JOIN = ['province', 'job_type', 'work_setup', 'available_from']


class YesNoSelect(forms.Select):
    """A saved yes/no shows again when the member comes back to update (a plain Select never matched True)."""
    def format_value(self, value):
        return [{True: 'true', False: 'false'}.get(value, value if value in ('true', 'false') else '')]


class TalentOptInForm(forms.ModelForm):
    join = forms.BooleanField(
        required=False, initial=False,
        label='Yes, include me in the BCN Talent Pool',
    )
    work_authorized = forms.NullBooleanField(
        required=False,
        label='Are you legally able to work in Canada?',
        widget=YesNoSelect(choices=[('', 'Select'), ('true', 'Yes'), ('false', 'No')]),
    )

    class Meta:
        model = TalentProfile
        fields = ['province', 'job_type', 'work_setup', 'relocation',
                  'relocation_cities', 'available_from', 'work_authorized']
        widgets = {
            'available_from': forms.DateInput(attrs={'type': 'date'}),
        }
        labels = {
            'province': 'Province you live in (or plan to move to)',
            'job_type': 'Open to',
            'work_setup': 'Work setup',
            'relocation': 'Willing to relocate?',
            'relocation_cities': 'Which cities? (optional)',
            'available_from': 'Earliest start date',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # "Select" instead of Django's "---------"
        for name in ('province', 'job_type', 'work_setup', 'relocation'):
            field = self.fields[name]
            if hasattr(field, 'choices'):
                field.choices = [('', 'Select') if value == '' else (value, label) for value, label in field.choices]

    def clean(self):
        data = super().clean()
        if data.get('join'):
            for f in REQUIRED_TO_JOIN:
                if not data.get(f):
                    self.add_error(f, 'Answer this to join the Talent Pool.')
            if data.get('work_authorized') is None:
                self.add_error('work_authorized', 'Please answer yes or no.')
        return data
