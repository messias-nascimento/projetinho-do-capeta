
from django.contrib import admin
from django import forms
from django.core.exceptions import ValidationError

from .models import Curso, Coordenador, Turma


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ('id', 'nome')



@admin.register(Coordenador)
class CoordenadorAdmin(admin.ModelAdmin):
    fields = (
        'nome_completo',
        'email',
        'curso',
        'usuario',
    )

    list_display = (
        'nome_completo',
        'email',
        'curso',
        'usuario',
    )

    search_fields = ('nome_completo', 'email')
    list_filter = ('curso',)



class TurmaForm(forms.ModelForm):

    class Meta:
        model = Turma
        fields = ('codigo',)

    def clean_codigo(self):
        codigo = self.cleaned_data['codigo'].strip().upper()

        if len(codigo) != 3:
            raise ValidationError(
                'O código precisa ter exatamente 3 caracteres.'
            )

        cursos = {
            '5': 'Informática',
            '2': 'Edificações',
            'S': 'Segurança do Trabalho',
            '4': 'Eletrotécnica',
        }

        if codigo[0] not in cursos:
            raise ValidationError('Código de curso inválido.')

        if codigo[1] not in ('1', '2'):
            raise ValidationError('Código de turno inválido.')

        if codigo[2] not in ('1', '2', '3'):
            raise ValidationError('Código de série inválido.')

        nome_curso = cursos[codigo[0]]

        try:
            curso = Curso.objects.get(nome__iexact=nome_curso)
        except Curso.DoesNotExist:
            raise ValidationError(
                f'O curso {nome_curso} ainda não está cadastrado.'
            )

        self.instance.curso = curso
        self.instance.turno = codigo[1]
        self.instance.serie = codigo[2]

        return codigo


@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    form = TurmaForm

    list_display = ('codigo', 'curso', 'turno', 'serie')
    search_fields = ('codigo',)
    list_filter = ('curso', 'turno', 'serie')
    ordering = ('codigo',)
