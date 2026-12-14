from django.core.exceptions import ValidationError
from django.db import models
from django.conf import settings


class Curso(models.Model):
    nome = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.nome


class Coordenador(models.Model):
    nome_completo = models.CharField(max_length=150)
    email = models.EmailField()

    curso = models.OneToOneField(
        Curso,
        on_delete=models.PROTECT,
        related_name='coordenador'
    )

    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='perfil_coordenador'
    )

    def __str__(self):
        return self.nome_completo


class Turma(models.Model):

    TURNO_CHOICES = [
        ('1', 'Manhã'),
        ('2', 'Tarde'),
    ]

    SERIE_CHOICES = [
        ('1', '1º ano'),
        ('2', '2º ano'),
        ('3', '3º ano'),
    ]

    codigo = models.CharField(
        max_length=3,
        unique=True,
        primary_key=True
    )

    curso = models.ForeignKey(
        Curso,
        on_delete=models.PROTECT,
        related_name='turmas'
    )

    turno = models.CharField(
        max_length=1,
        choices=TURNO_CHOICES
    )

    serie = models.CharField(
        max_length=1,
        choices=SERIE_CHOICES
    )


    def clean(self):
        super().clean()

        if not self.codigo or not self.curso_id or not self.turno or not self.serie:
            return

        codigos_cursos = {
            'Informática': '5',
            'Edificações': '2',
            'Segurança do Trabalho': 'S',
            'Eletrotécnica': '4',
        }

        codigo_curso = codigos_cursos.get(self.curso.nome)

        if codigo_curso is None:
            raise ValidationError({
                'curso': 'Curso sem código de identificação configurado.'
            })

        codigo_esperado = (
            f'{codigo_curso}{self.turno}{self.serie}'
        )

        if self.codigo.upper() != codigo_esperado:
            raise ValidationError({
                'codigo': (
                    'O código não corresponde ao curso, turno e série selecionados. '
                    f'O código correto seria {codigo_esperado}.'
                    )
            })


    def __str__(self):
        return self.codigo
