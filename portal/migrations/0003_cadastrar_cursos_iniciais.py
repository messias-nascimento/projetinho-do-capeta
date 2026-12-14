
from django.db import migrations


def cadastrar_cursos(apps, schema_editor):
    Curso = apps.get_model('portal', 'Curso')

    cursos = [
        'Informática',
        'Edificações',
        'Segurança do Trabalho',
        'Eletrotécnica',
    ]

    for nome in cursos:
        Curso.objects.get_or_create(nome=nome)


class Migration(migrations.Migration):

    dependencies = [
        ('portal', '0002_turma'),
    ]

    operations = [
        migrations.RunPython(
            cadastrar_cursos,
            reverse_code=migrations.RunPython.noop
        ),
    ]
