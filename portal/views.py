
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .forms import ImportacaoPlanilhaForm, ConselhoClasseForm
from portal.services.leitor_excel import ler_planilha
from portal.services.importador import importar_dados
from django.contrib import messages
from django.db import IntegrityError, transaction

from .models import (
    Curso, Coordenador, Turma, Aluno,
    Etapa, ComponenteEtapa, RegistroEtapa, RegistroComponente,
    HistoricoImportacao, TurmaConselho, ConselhoClasse, RegistroConselho,
)


@login_required
def home(request):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso',
            'usuario'
        ).get(usuario=request.user)

    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    turmas = Turma.objects.filter(
        curso=coordenador.curso
    ).order_by('codigo')

    conselhos_em_andamento = (
        ConselhoClasse.objects
        .filter(
            curso=coordenador.curso,
            status='aberto'
        )
        .prefetch_related('turmas')
        .order_by('-ano_letivo', 'etapa')
    )

    ultimas_importacoes = (
        HistoricoImportacao.objects
        .filter(turma__curso=coordenador.curso)
        .select_related('turma')
        .order_by('-data_importacao')[:5]
    )

    context = {
        'coordenador': coordenador,
        'curso': coordenador.curso,
        'turmas': turmas,
        'conselhos_em_andamento': conselhos_em_andamento,
        'ultimas_importacoes': ultimas_importacoes,
    }

    return render(request, 'portal/home.html', context)

@login_required
def lista_turmas(request):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso',
            'usuario'
        ).get(usuario=request.user)

    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    turmas = Turma.objects.filter(
        curso=coordenador.curso
    ).order_by('codigo')

    form_conselho = ConselhoClasseForm(
        coordenador=coordenador
    )

    context = {
        'coordenador': coordenador,
        'turmas': turmas,
        'form_conselho': form_conselho,
    }

    return render(request, 'portal/turmas.html', context)

@login_required
def importar_planilha(request):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)

    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    if request.method == 'POST':
        form = ImportacaoPlanilhaForm(
            request.POST,
            request.FILES,
            coordenador=coordenador
        )

        if form.is_valid():
            turma = form.cleaned_data['turma']
            arquivo = form.cleaned_data['arquivo']

            try:
                dados = ler_planilha(arquivo)
                resultado = importar_dados(dados, turma)

                HistoricoImportacao.objects.create(
                    arquivo=arquivo.name,
                    turma=turma,
                    quantidade_alunos=resultado['alunos'],
                    status='sucesso',
                    mensagem='Importação concluída com sucesso.'
                )

                return redirect('importar_planilha')

            except ValueError as erro:
                HistoricoImportacao.objects.create(
                    arquivo=arquivo.name,
                    turma=turma,
                    status='erro',
                    mensagem=str(erro)
                )

                form.add_error('arquivo', str(erro))

            except Exception:
                HistoricoImportacao.objects.create(
                    arquivo=arquivo.name,
                    turma=turma,
                    status='erro',
                    mensagem='Ocorreu um erro durante a importação.'
                )

                form.add_error(
                    None,
                    'Ocorreu um erro durante a importação. '
                    'Nenhuma alteração parcial foi mantida.'
                )

    else:
        form = ImportacaoPlanilhaForm(
            coordenador=coordenador
        )

    historico = HistoricoImportacao.objects.filter(
        turma__curso=coordenador.curso
    )

    return render(request, 'portal/importacao.html', {
        'form': form,
        'coordenador': coordenador,
        'historico': historico,
    })

@login_required
def alunos_turma(request, codigo):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)

    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    turma = Turma.objects.filter(
        codigo=codigo,
        curso=coordenador.curso
    ).first()

    if turma is None:
        return HttpResponseForbidden(
            'Esta turma não pertence ao seu curso.'
        )

    alunos = turma.alunos.all().order_by('nome_completo')

    return render(request, 'portal/alunos.html', {
        'coordenador': coordenador,
        'turma': turma,
        'alunos': alunos,
    })


NOMES_COMPONENTES = {
    'INT.3899': 'Desenho Assistido por Computador',
    'INT.3900': 'Materiais de Construção',
    'INT.3901': 'Desenho Arquitetônico I',
    'INT.3902': 'Informática',
    'INT.3903': 'Física',
    'INT.3904': 'Química',
    'INT.3905': 'Educação Física',
    'INT.3906': 'Filosofia',
    'INT.3907': 'Sociologia',
    'INT.3908': 'Artes',
    'INT.3909': 'Matemática',
    'INT.3910': 'Biologia',
    'INT.3911': 'Língua Inglesa',
    'INT.3912': 'Geografia',
    'INT.3913': 'História',
    'INT.3914': 'Língua Portuguesa',
}


@login_required
def detalhes_aluno(request, codigo, aluno_id):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)

    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    turma = Turma.objects.filter(
        codigo=codigo,
        curso=coordenador.curso
    ).first()

    if turma is None:
        return HttpResponseForbidden(
            'Esta turma não pertence ao seu curso.'
        )

    aluno = Aluno.objects.filter(
        id=aluno_id,
        turma=turma
    ).first()

    if aluno is None:
        return HttpResponseForbidden(
            'Aluno não encontrado nesta turma.'
        )

    
    etapa_selecionada = request.GET.get('etapa', 'todas')

    registros_etapa = (
        RegistroEtapa.objects
        .filter(aluno=aluno, etapa__turma=turma)
        .select_related('etapa')
        .prefetch_related('etapa__componentes')
        .order_by('etapa__nome')
    )

    if etapa_selecionada != 'todas':
        registros_etapa = registros_etapa.filter(
            etapa__nome=etapa_selecionada
        )

    registros_componentes = (
        RegistroComponente.objects
        .filter(aluno=aluno, componente__etapa__turma=turma)
        .select_related('componente')
    )

    registros_por_componente = {
        registro.componente_id: registro
        for registro in registros_componentes
    }

    etapas = []

    for registro_etapa in registros_etapa:
        componentes = []

        for componente in registro_etapa.etapa.componentes.all():
            registro = registros_por_componente.get(componente.id)

            componentes.append({
                'codigo': componente.codigo,
                'nome': NOMES_COMPONENTES.get(
                    componente.codigo,
                    componente.codigo
                ),
                'carga_horaria': componente.carga_horaria,
                'nota': registro.nota if registro else '',
                'faltas': registro.faltas if registro else '',
                'situacao': registro.situacao if registro else '',
            })

        etapas.append({
            'nome': registro_etapa.etapa.get_nome_display(),
            'media': registro_etapa.media,
            'componentes': componentes,
        })

    return render(request, 'portal/detalhes_aluno.html', {
        'coordenador': coordenador,
        'turma': turma,
        'aluno': aluno,
        'etapas': etapas,
        'etapa_selecionada': etapa_selecionada,
    })

   

@login_required
def criar_conselho(request):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)

    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    if request.method != 'POST':
        return redirect('turmas')

    form = ConselhoClasseForm(
        request.POST,
        coordenador=coordenador
    )

    if form.is_valid():                                                                                                                                                                                                                                                                                                                                                                  
        try:
            with transaction.atomic():
                conselho = form.save(commit=False)
                conselho.curso = coordenador.curso
                conselho.save()

                turmas = form.cleaned_data['turmas']

                TurmaConselho.objects.bulk_create([
                    TurmaConselho(
                        conselho=conselho,
                        turma=turma
                    )
                    for turma in turmas
                ])

            messages.success(
                request,
                'Conselho de Classe registrado com sucesso!'
            )
            return redirect('turmas')

        except IntegrityError:
            form.add_error(
                None,
                'Já existe um conselho para esse curso, ano e etapa.'                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       
            )
                                                                                                                                                                                                                 
    turmas = Turma.objects.filter(
        curso=coordenador.curso
    ).order_by('codigo')

    return render(request, 'portal/turmas.html', {
        'coordenador': coordenador,
        'turmas': turmas,
        'form_conselho': form,
    })



@login_required
def conselhos(request):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)
    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    conselhos = (
        ConselhoClasse.objects
        .filter(curso=coordenador.curso)
        .prefetch_related('turmas')
        .order_by('-ano_letivo', 'etapa')
    )
    conselhos_abertos = conselhos.filter(status='aberto')

    return render(request, 'portal/conselhos.html', {
        'coordenador': coordenador,
        'curso': coordenador.curso,
        'conselhos': conselhos,
        'conselhos_abertos': conselhos_abertos,

    })


@login_required
def turmas_conselho(request, conselho_id):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)
    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    try:
        conselho = ConselhoClasse.objects.get(
            id=conselho_id,
            curso=coordenador.curso
        )
    except ConselhoClasse.DoesNotExist:
        return HttpResponseForbidden(
            'Conselho não encontrado ou sem permissão de acesso.'
        )

    turmas = conselho.turmas.all().order_by('codigo')

    return render(request, 'portal/turma_conselhos.html', {
    'coordenador': coordenador,
    'turmas': turmas,
    'conselho': conselho,
    })

@login_required
def alunos_conselho(request, conselho_id, codigo):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)
    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    try:
        conselho = ConselhoClasse.objects.get(
            id=conselho_id,
            curso=coordenador.curso
        )
    except ConselhoClasse.DoesNotExist:
        return HttpResponseForbidden(
            'Conselho não encontrado ou sem permissão de acesso.'
        )

    try:
        turma = conselho.turmas.get(codigo=codigo)
    except Turma.DoesNotExist:
        return HttpResponseForbidden(
            'Esta turma não pertence ao conselho selecionado.'
        )

    alunos = turma.alunos.all().order_by('nome_completo')

    return render(request, 'portal/alunos_conselho.html', {
        'coordenador': coordenador,
        'conselho': conselho,
        'turma': turma,
        'alunos': alunos,
    })




@login_required
def detalhes_aluno_conselho(request, conselho_id, codigo, aluno_id):
    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)
    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    try:
        conselho = ConselhoClasse.objects.get(
            id=conselho_id,
            curso=coordenador.curso
        )
    except ConselhoClasse.DoesNotExist:
        return HttpResponseForbidden(
            'Conselho não encontrado ou sem permissão de acesso.'
        )

    try:
        turma = conselho.turmas.get(codigo=codigo)
    except Turma.DoesNotExist:
        return HttpResponseForbidden(
            'Esta turma não pertence ao conselho selecionado.'
        )

    try:
        aluno = Aluno.objects.get(
            id=aluno_id,
            turma=turma
        )
    except Aluno.DoesNotExist:
        return HttpResponseForbidden(
            'Aluno não encontrado nesta turma.'
        )

    registro, criado = RegistroConselho.objects.get_or_create(
        conselho=conselho,
        aluno=aluno
    )

    # Busca a etapa correspondente ao conselho
    registro_etapa = RegistroEtapa.objects.filter(
        aluno=aluno,
        etapa__turma=turma,
        etapa__nome=conselho.etapa
    ).select_related('etapa').first()

    etapas = []

    if registro_etapa:
        registros_componentes = RegistroComponente.objects.filter(
            aluno=aluno,
            componente__etapa=registro_etapa.etapa
        ).select_related('componente')

        registros_por_componente = {
            item.componente_id: item
            for item in registros_componentes
        }

        componentes = []

        for componente in registro_etapa.etapa.componentes.all():
            item = registros_por_componente.get(componente.id)

            componentes.append({
                'codigo': componente.codigo,
                'nome': NOMES_COMPONENTES.get(
                    componente.codigo,
                    componente.codigo
                ),
                'carga_horaria': componente.carga_horaria,
                'nota': item.nota if item else '',
                'faltas': item.faltas if item else '',
                'situacao': item.situacao if item else '',
            })

        etapas.append({
            'nome': registro_etapa.etapa.get_nome_display(),
            'media': registro_etapa.media,
            'componentes': componentes,
        })

    if request.method == 'POST':
        if conselho.status == 'finalizado':
            return HttpResponseForbidden(
                'Este conselho já foi finalizado e não permite alterações.'
            )

        registro.observacoes = request.POST.get('observacoes', '')
        registro.dificuldades = request.POST.get('dificuldades', '')
        registro.avancos = request.POST.get('avancos', '')
        registro.encaminhamentos = request.POST.get('encaminhamentos', '')
        registro.parecer_final = request.POST.get('parecer_final', '')

        registro.save()

        messages.success(request, 'Registro do aluno salvo com sucesso!')

        return redirect(
            'detalhes_aluno_conselho',
            conselho_id=conselho.id,
            codigo=turma.codigo,
            aluno_id=aluno.id
        )

    return render(request, 'portal/detalhes_aluno_conselho.html', {
        'coordenador': coordenador,
        'conselho': conselho,
        'turma': turma,
        'aluno': aluno,
        'registro': registro,
        'etapas': etapas,
    })

@login_required
def encerrar_conselho(request, conselho_id):
    if request.method != 'POST':
        return HttpResponseForbidden(
            'O encerramento deve ser realizado por uma solicitação POST.'
        )

    try:
        coordenador = Coordenador.objects.select_related(
            'curso'
        ).get(usuario=request.user)
    except Coordenador.DoesNotExist:
        return HttpResponseForbidden(
            'Este usuário não possui cadastro de coordenador.'
        )

    try:
        conselho = ConselhoClasse.objects.get(
            id=conselho_id,
            curso=coordenador.curso
        )
    except ConselhoClasse.DoesNotExist:
        return HttpResponseForbidden(
            'Conselho não encontrado ou sem permissão de acesso.'
        )

    if conselho.status == 'finalizado':
        messages.warning(request, 'Este conselho já foi finalizado.')
        return redirect('conselhos')

    from django.utils import timezone

    conselho.status = 'finalizado'
    conselho.data_finalizacao = timezone.now()
    conselho.save(update_fields=['status', 'data_finalizacao'])

    messages.success(request, 'Conselho finalizado com sucesso!')

    return redirect('conselhos')
