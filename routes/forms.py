from django import forms
from .models import AirportNode

INPUT_CLASS = "w-full rounded-lg border border-gray-300 bg-white px-4 py-2 text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
SELECT_CLASS = "w-full rounded-lg border border-gray-300 bg-white px-4 py-2 text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500"


class AirportNodeForm(forms.ModelForm):
    class Meta:
        model = AirportNode
        fields = ['airport_code', 'parent', 'position', 'distance_from_parent']
        widgets = {
            'airport_code': forms.TextInput(attrs={
                'class': INPUT_CLASS,
                'placeholder': 'Enter airport code (e.g. A)'
            }),
            'parent': forms.Select(attrs={
                'class': SELECT_CLASS
            }),
            'position': forms.Select(attrs={
                'class': SELECT_CLASS
            }),
            'distance_from_parent': forms.NumberInput(attrs={
                'class': INPUT_CLASS,
                'placeholder': 'Enter distance in KM'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        parent = cleaned_data.get('parent')
        position = cleaned_data.get('position')
        distance = cleaned_data.get('distance_from_parent')

        if position == 'ROOT':
            if parent:
                raise forms.ValidationError("Root node cannot have a parent.")
            if distance is not None:
                raise forms.ValidationError("Root node cannot have distance from parent.")

        if position in ['LEFT', 'RIGHT']:
            if not parent:
                raise forms.ValidationError("Left/Right node must have a parent.")
            if distance is None:
                raise forms.ValidationError("Distance from parent is required.")

        return cleaned_data


class PathSearchForm(forms.Form):
    airport_code = forms.CharField(
        max_length=10,
        widget=forms.TextInput(attrs={
            'class': INPUT_CLASS,
            'placeholder': 'Enter airport code (e.g. D)'
        })
    )

    def clean_airport_code(self):
        return self.cleaned_data['airport_code'].strip().upper()