"""Extra password rule: at least one number and one special character."""
from django.core.exceptions import ValidationError


class NumberAndSymbolValidator:
    def validate(self, password, user=None):
        if not any(c.isdigit() for c in password) or all(c.isalnum() for c in password):
            raise ValidationError(
                'Your password must include at least one number and one special character (like ! @ # $).',
                code='password_needs_number_and_symbol')

    def get_help_text(self):
        return 'Your password must include at least one number and one special character.'
