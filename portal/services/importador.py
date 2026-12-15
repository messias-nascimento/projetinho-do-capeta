
from collections import Counter

from django.db import transaction

from portal.models import (
    Aluno,
    Etapa,
    ComponenteEtapa,
    RegistroEtapa,
    RegistroComponente,
)


ETAPAS = {
    'Etapa 1': '1',
    'Etapa 2': '2',
    'Etapa 3': '3',
    'Etapa 4': '4',
    'Etapa Final': 'F',
}


@transaction.atomic
def importar_dados(dados, turma):
    # 1. Validar as cinco etapas
    if list(dados.keys()) != list(ETAPAS.keys()):
        raise ValueError('As cinco etapas esperadas não foram encontradas.')

    nomes_referencia = [
        aluno['nome'] for aluno in dados['Etapa 1']
    ]

    if len(nomes_referencia) != 48:
        raise ValueError('A planilha deve conter 48 alunos.')

    for nome_etapa, alunos in dados.items():
        nomes = [aluno['nome'] for aluno in alunos]

        if Counter(nomes) != Counter(nomes_referencia):
            raise ValueError(
                f'A lista de alunos está diferente na aba {nome_etapa}.'
            )

    # 2. Localizar alunos já cadastrados na turma
    alunos_existentes = Aluno.objects.filter(turma=turma)

    alunos_por_nome = {}

    for aluno in alunos_existentes:
        alunos_por_nome.setdefault(
            aluno.nome_completo, []
        ).append(aluno)

    alunos_final = {}

    for nome in nomes_referencia:
        encontrados = alunos_por_nome.get(nome, [])

        if len(encontrados) > 1:
            raise ValueError(
                f'Existem alunos duplicados com o nome: {nome}'
            )

        if encontrados:
            alunos_final[nome] = encontrados[0]
        else:
            novo_aluno = Aluno.objects.create(
                nome_completo=nome,
                turma=turma
            )
            alunos_final[nome] = novo_aluno

    # 3. Apagar somente os registros acadêmicos antigos
    Etapa.objects.filter(turma=turma).delete()

    # 4. Criar etapas, componentes e registros
    total_componentes = 0
    total_registros = 0

    for nome_etapa, codigo_etapa in ETAPAS.items():
        lista_alunos = dados[nome_etapa]

        etapa = Etapa.objects.create(
            turma=turma,
            nome=codigo_etapa
        )

        primeiro_aluno = lista_alunos[0]

        componentes = []

        for item in primeiro_aluno['componentes']:
            componente = ComponenteEtapa.objects.create(
                etapa=etapa,
                codigo=item['codigo'],
                ordem=item['ordem'],
                carga_horaria=item['carga_horaria']
            )
            componentes.append(componente)

        registros_etapa = []
        registros_componentes = []

        for item_aluno in lista_alunos:
            aluno = alunos_final[item_aluno['nome']]

            registros_etapa.append(
                RegistroEtapa(
                    aluno=aluno,
                    etapa=etapa,
                    media=item_aluno['media']
                )
            )

            for indice, item_componente in enumerate(
                item_aluno['componentes']
            ):
                registros_componentes.append(
                    RegistroComponente(
                        aluno=aluno,
                        componente=componentes[indice],
                        nota=item_componente['nota'],
                        faltas=item_componente['faltas'],
                        situacao=item_componente['situacao']
                    )
                )

        RegistroEtapa.objects.bulk_create(registros_etapa)
        RegistroComponente.objects.bulk_create(
            registros_componentes,
            batch_size=500
        )

        total_componentes += len(componentes)
        total_registros += len(registros_componentes)

    return {
        'alunos': len(nomes_referencia),
        'etapas': len(ETAPAS),
        'componentes': total_componentes,
        'registros': total_registros,
    }
