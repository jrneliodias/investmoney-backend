from django import forms


class DisableValidationModelForm(forms.ModelForm):
    """
    A base ModelForm that disables validation for all fields.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make all fields not required
        for field in self.fields.values():
            field.required = False

    def clean(self):
        """
        Override clean to ensure no validation errors.
        """
        cleaned_data = super().clean()
        # Return cleaned data without validation logic
        return cleaned_data
