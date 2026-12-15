from django import forms
from .models import Turma, ConselhoClasse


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

class ConselhoClasseForm(forms.ModelForm):

    turmas = forms.ModelMultipleChoiceField(
        queryset=Turma.objects.none(),
        label='Turmas participantes',
        widget=forms.CheckboxSelectMultiple(),
        help_text='Selecione as turmas que participarão do conselho.'
    )

    class Meta:
        model = ConselhoClasse
        fields = ['ano_letivo', 'etapa', 'turmas']

        labels = {
            'ano_letivo': 'Ano letivo',
            'etapa': 'Etapa do conselho',
        }

    

    def __init__(self, *args, coordenador=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['ano_letivo'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'Ex.: 2026',
            'min': '2026',
            'max': '2100',
        })

        self.fields['etapa'].widget.attrs.update({
            'class': 'form-select',
        })

        self.fields['turmas'].widget.attrs.update({
            'class': 'turmas-checkboxes',
        })

        if coordenador:
            self.fields['turmas'].queryset = Turma.objects.filter(
                curso=coordenador.curso
            ).order_by('codigo')
