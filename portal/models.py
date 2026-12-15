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

class Aluno(models.Model):
    nome_completo = models.CharField(max_length=200)

    turma = models.ForeignKey(
        Turma,
        on_delete=models.PROTECT,
        related_name='alunos'
    )

    def __str__(self):
        return self.nome_completo


class Etapa(models.Model):
    NOME_CHOICES = [
        ('1', 'Etapa 1'),
        ('2', 'Etapa 2'),
        ('3', 'Etapa 3'),
        ('4', 'Etapa 4'),
        ('F', 'Etapa Final'),
    ]

    turma = models.ForeignKey(
        Turma,
        on_delete=models.CASCADE,
        related_name='etapas'
    )

    nome = models.CharField(
        max_length=1,
        choices=NOME_CHOICES
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['turma', 'nome'],
                name='etapa_unica_por_turma'
            )
        ]

    def __str__(self):
        return f'{self.get_nome_display()} - {self.turma}'


class ComponenteEtapa(models.Model):
    etapa = models.ForeignKey(
        Etapa,
        on_delete=models.CASCADE,
        related_name='componentes'
    )

    codigo = models.CharField(max_length=30)
    ordem = models.PositiveSmallIntegerField()
    carga_horaria = models.CharField(max_length=30, blank=True)

    class Meta:
        ordering = ['ordem']
        constraints = [
            models.UniqueConstraint(
                fields=['etapa', 'ordem'],
                name='componente_unico_por_ordem'
            )
        ]

    def __str__(self):
        return f'{self.codigo} - {self.etapa}'


class RegistroEtapa(models.Model):
    aluno = models.ForeignKey(
        Aluno,
        on_delete=models.CASCADE,
        related_name='registros_etapa'
    )

    etapa = models.ForeignKey(
        Etapa,
        on_delete=models.CASCADE,
        related_name='registros'
    )

    media = models.CharField(max_length=30, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['aluno', 'etapa'],
                name='registro_unico_por_aluno_etapa'
            )
        ]


class RegistroComponente(models.Model):
    aluno = models.ForeignKey(
        Aluno,
        on_delete=models.CASCADE,
        related_name='registros_componentes'
    )

    componente = models.ForeignKey(
        ComponenteEtapa,
        on_delete=models.CASCADE,
        related_name='registros'
    )

    nota = models.CharField(max_length=30, blank=True)
    faltas = models.CharField(max_length=30, blank=True)
    situacao = models.CharField(max_length=30, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['aluno', 'componente'],
                name='registro_unico_por_aluno_componente'
            )
        ]

class HistoricoImportacao(models.Model):

    STATUS_CHOICES = [
        ('sucesso', 'Concluída'),
        ('erro', 'Falha'),
    ]

    arquivo = models.CharField(max_length=255)

    data_importacao = models.DateTimeField(auto_now_add=True)

    turma = models.ForeignKey(
        Turma,
        on_delete=models.PROTECT,
        related_name='historico_importacoes',
        null=True,
        blank=True
    )

    quantidade_alunos = models.PositiveIntegerField(default=0)

    quantidade_cadastrados = models.PositiveIntegerField(default=0)

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES
    )

    mensagem = models.TextField(blank=True)

    class Meta:
        ordering = ['-data_importacao']

    def __str__(self):
        return f'{self.arquivo} - {self.get_status_display()}'


class ConselhoClasse(models.Model):

    ETAPA_CHOICES = [
        ('1', '1ª Etapa'),
        ('2', '2ª Etapa'),
        ('3', '3ª Etapa'),
        ('4', '4ª Etapa'),
    ]

    STATUS_CHOICES = [
        ('aberto', 'Em andamento'),
        ('finalizado', 'Finalizado'),
    ]

    curso = models.ForeignKey(
        Curso,
        on_delete=models.PROTECT,
        related_name='conselhos'
    )

    ano_letivo = models.PositiveIntegerField()

    etapa = models.CharField(
        max_length=1,
        choices=ETAPA_CHOICES
    )

    data_criacao = models.DateTimeField(auto_now_add=True)

    data_finalizacao = models.DateTimeField(
        null=True,
        blank=True
    )

    status = models.CharField(
        max_length=12,
        choices=STATUS_CHOICES,
        default='aberto'
    )

    turmas = models.ManyToManyField(
        Turma,
        through='TurmaConselho',
        related_name='conselhos'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['curso', 'ano_letivo', 'etapa'],
                name='conselho_unico_curso_ano_etapa'
            )
        ]
        ordering = ['-ano_letivo', 'etapa']

    def __str__(self):
        return f'{self.curso} - {self.ano_letivo} - {self.get_etapa_display()}'

class TurmaConselho(models.Model):

    conselho = models.ForeignKey(
        ConselhoClasse,
        on_delete=models.CASCADE,
        related_name='turmas_vinculadas'
    )

    turma = models.ForeignKey(
        Turma,
        on_delete=models.PROTECT,
        related_name='vinculos_conselho'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['conselho', 'turma'],
                name='turma_unica_por_conselho'
            )
        ]

    def __str__(self):
        return f'{self.conselho} - {self.turma}'

class RegistroConselho(models.Model):

    conselho = models.ForeignKey(
        ConselhoClasse,
        on_delete=models.CASCADE,
        related_name='registros'
    )

    aluno = models.ForeignKey(
        Aluno,
        on_delete=models.PROTECT,
        related_name='registros_conselho'
    )

    observacoes = models.TextField(blank=True)
    dificuldades = models.TextField(blank=True)
    avancos = models.TextField(blank=True)
    encaminhamentos = models.TextField(blank=True)
    parecer_final = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['conselho', 'aluno'],
                name='registro_unico_aluno_conselho'
            )
        ]

    def __str__(self):
        return f'{self.aluno} - {self.conselho}'

