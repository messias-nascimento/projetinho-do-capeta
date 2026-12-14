
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden

from .models import Coordenador, Turma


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

    context = {
        'coordenador': coordenador,
        'curso': coordenador.curso,
        'turmas': turmas,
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

    context = {
        'coordenador': coordenador,
        'turmas': turmas,
    }

    return render(request, 'portal/turmas.html', context)