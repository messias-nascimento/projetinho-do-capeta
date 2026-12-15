from django import forms
from .models import Turma


class ImportacaoPlanilhaForm(forms.Form):

    turma = forms.ModelChoiceField(
        queryset=Turma.objects.none(),
        label='Turma de destino',
        empty_label='Selecione uma turma'
    )

    arquivo = forms.FileField(
        label='Planilha Excel'
    )

    def __init__(self, *args, coordenador=None, **kwargs):
        super().__init__(*args, **kwargs)

        if coordenador:
            self.fields['turma'].queryset = Turma.objects.filter(
                curso=coordenador.curso
            ).order_by('codigo')

    def clean_arquivo(self):
        arquivo = self.cleaned_data['arquivo']

        if not arquivo.name.lower().endswith('.xlsx'):
            raise forms.ValidationError(
                'Envie uma planilha no formato .xlsx.'
            )

        return arquivo