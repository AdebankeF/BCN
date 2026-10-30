"""Extra password rule: at least one number and one special character."""
from django.core.exceptions import ValidationError


class NumberAndSymbolValidator:
    def validate(self, password, user=None):
        no_number = not any(c.isdigit() for c in password)
        no_symbol = all(c.isalnum() for c in password)
        if no_number or no_symbol:
            # Name only what's missing, so nobody is told to add a number they already have
            missing = ('a number and a symbol (like ! @ # $)' if no_number and no_symbol
                       else 'a number' if no_number else 'a symbol (like ! @ # $)')
            raise ValidationError(f'Add {missing} to your password.', code='password_needs_number_and_symbol')

    def get_help_text(self):
        return 'Your password must include at least one number and one special character.'
