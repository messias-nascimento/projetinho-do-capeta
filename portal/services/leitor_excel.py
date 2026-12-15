
from openpyxl import load_workbook


ETAPAS_ESPERADAS = [
    'Etapa 1',
    'Etapa 2',
    'Etapa 3',
    'Etapa 4',
    'Etapa Final',
]


def ler_valor(valor):
    if valor is None:
        return ''
    return str(valor).strip()


def ler_planilha(arquivo):
    try:
        workbook = load_workbook(
            arquivo,
            data_only=True,
            read_only=True
        )
    except Exception as erro:
        raise ValueError(
            'Não foi possível abrir a planilha Excel.'
        ) from erro

    try:
        if workbook.sheetnames != ETAPAS_ESPERADAS:
            raise ValueError(
                'A planilha deve conter as cinco abas esperadas.'
            )

        resultado = {}

        for nome_etapa in ETAPAS_ESPERADAS:
            planilha = workbook[nome_etapa]

            alunos = []
            codigos = []
            cargas = []

            for numero_linha, linha in enumerate(
                planilha.iter_rows(
                    min_row=1,
                    max_col=59,
                    values_only=True
                ),
                start=1
            ):
                if numero_linha == 1:
                    if ler_valor(linha[0]) != 'Aluno':
                        raise ValueError(
                            f'Cabeçalho inválido em {nome_etapa}.'
                        )

                    codigos = [
                        ler_valor(linha[coluna])
                        for coluna in range(1, 58, 3)
                    ]

                    if len(codigos) != 19 or not all(codigos):
                        raise ValueError(
                            f'Códigos de componentes inválidos em {nome_etapa}.'
                        )

                    continue

                if numero_linha == 2:
                    cargas = [
                        ler_valor(linha[coluna])
                        for coluna in range(1, 58, 3)
                    ]
                    continue

                if numero_linha == 3:
                    if ler_valor(linha[0]) != '':
                        raise ValueError(
                            f'Cabeçalho inesperado em {nome_etapa}.'
                        )

                    for indice, esperado in enumerate(
                        ['N', 'F', 'Sit.']
                    ):
                        for coluna in range(1 + indice, 58, 3):
                            if ler_valor(linha[coluna]) != esperado:
                                raise ValueError(
                                    f'Colunas inválidas em {nome_etapa}.'
                                )
                    continue

                nome = ler_valor(linha[0])

                if not nome:
                    continue

                componentes = []

                for indice, codigo in enumerate(codigos):
                    coluna = 1 + indice * 3

                    componentes.append({
                        'codigo': codigo,
                        'ordem': indice + 1,
                        'carga_horaria': cargas[indice],
                        'nota': ler_valor(linha[coluna]),
                        'faltas': ler_valor(linha[coluna + 1]),
                        'situacao': ler_valor(linha[coluna + 2]),
                    })

                alunos.append({
                    'nome': nome,
                    'media': ler_valor(linha[58]),
                    'componentes': componentes,
                })

            nomes = [aluno['nome'] for aluno in alunos]

            if len(nomes) != len(set(nomes)):
                raise ValueError(
                    f'Existem nomes repetidos em {nome_etapa}.'
                )

            if len(alunos) != 48:
                raise ValueError(
                    f'{nome_etapa}: esperados 48 alunos, '
                    f'mas foram encontrados {len(alunos)}.'
                )

            resultado[nome_etapa] = alunos

        return resultado

    finally:
        workbook.close()
