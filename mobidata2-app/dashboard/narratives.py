# Texto editorial da home. Separado do código dos gráficos para permitir
# edição sem tocar em Python.

SUMARIO_HOME = (
    "Em 2024, o STCO transportou 332 milhões de passageiros — estável "
    "em relação a 2023 (+0,3%), mas 21% abaixo do patamar pré-pandemia. "
    "A frota continuou encolhendo (1.921 veículos, o menor valor da série "
    "iniciada em 2012), enquanto a idade média atingiu 8,4 anos, o maior "
    "valor já registrado."
)

KPIS_HOME = [
    {'label': 'Passageiros STCO', 'valor': '332 mi',
     'delta': '+0,3% vs 2023', 'delta_direcao': 'up'},
    {'label': 'Frota total', 'valor': '1.921',
     'delta': '-37 vs 2023', 'delta_direcao': 'down'},
    {'label': 'Idade média da frota', 'valor': '8,4 anos',
     'delta': 'recorde da série', 'delta_direcao': 'down'},
    {'label': 'Assaltos por viagem', 'valor': '0,13',
     'delta': 'dez/2024', 'delta_direcao': 'neutral'},
    {'label': 'Passageiros do metrô', 'valor': '118 mi',
     'delta': '+16% vs 2023', 'delta_direcao': 'up'},
    {'label': 'Frota climatizada', 'valor': '30%',
     'delta': '+5 p.p. vs 2023', 'delta_direcao': 'up'},
]

NARRATIVAS = {
    'renovacao-da-frota': (
        "A idade média da frota do STCO subiu de 4,3 anos em 2015 para "
        "8,4 anos em 2024 — quase o dobro em uma década. As aquisições "
        "de veículos novos caíram de 253 para 84 no mesmo período, "
        "enquanto a reposição com veículos usados ganhou peso a partir de 2022."
    ),
}

FONTES = {
    'renovacao-da-frota': 'Anuários de Transportes Urbanos de Salvador, 2015–2024',
}