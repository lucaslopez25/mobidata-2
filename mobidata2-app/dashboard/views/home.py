from django.shortcuts import render

from dashboard.narratives import SUMARIO_HOME, KPIS_HOME
from dashboard.sections import renovacao_da_frota


def _agrupar_por_categoria(secoes):
    """Agrupa seções em [{nome, secoes:[...]}] preservando a ordem."""
    categorias = []
    for secao in secoes:
        if not categorias or categorias[-1]['nome'] != secao['categoria']:
            categorias.append({'nome': secao['categoria'], 'secoes': []})
        categorias[-1]['secoes'].append(secao)
    return categorias


def home(request):
    secoes = [
        renovacao_da_frota.get_secao(),
    ]

    context = {
        'sumario': SUMARIO_HOME,
        'kpis': KPIS_HOME,
        'secoes': secoes,
        'categorias': _agrupar_por_categoria(secoes),
    }
    return render(request, 'home.html', context)