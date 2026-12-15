from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('turmas/', views.lista_turmas, name='turmas'),
    path('importar/', views.importar_planilha, name='importar_planilha'),
    path(
    'turmas/<str:codigo>/alunos/',
    views.alunos_turma,
    name='alunos_turma'
    ),
    path(
    'turmas/<str:codigo>/alunos/<int:aluno_id>/',
    views.detalhes_aluno,
    name='detalhes_aluno'
    ),
    path(
    'conselho/criar/',
    views.criar_conselho,
    name='criar_conselho'
    ),
    path('conselhos/', views.conselhos, name='conselhos'),
    path(
        'conselhos/<int:conselho_id>/turma/<str:codigo>/',
        views.alunos_conselho,
        name='alunos_conselho'
    ),
    path(
        'conselhos/<int:conselho_id>/turma/<str:codigo>/aluno/<int:aluno_id>/',
        views.detalhes_aluno_conselho,
        name='detalhes_aluno_conselho'
    ),
    path(
        'conselhos/<int:conselho_id>/',
        views.turmas_conselho,
        name='turmas_conselho'
    ),

    path(
        'conselhos/<int:conselho_id>/encerrar/',
        views.encerrar_conselho,
        name='encerrar_conselho'
    ),

]
