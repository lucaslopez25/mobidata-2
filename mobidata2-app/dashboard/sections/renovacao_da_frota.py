from django.urls import reverse

from dashboard.charts_and_data import (
    historico_idade_media_da_frota,
    aquisicoes_onibus_novos_por_ano,
    aquisicoes_onibus_novos_por_mes,
    aquisicoes_onibus_usados_por_mes,
)
from dashboard.narratives import NARRATIVAS, FONTES
from dashboard.sections._helpers import figura_para_html


def get_secao():
    return {
        'id': 'renovacao-da-frota',
        'categoria': 'Ônibus Municipal',
        'titulo': 'Idade e Renovação da Frota',
        'narrativa': NARRATIVAS.get('renovacao-da-frota', ''),
        'kpis_inline': [
            {'valor': '8,4 anos', 'label': 'Idade média em 2024'},
            {'valor': '84', 'label': 'Ônibus novos em 2024'},
            {'valor': '1.921', 'label': 'Frota total em 2024'},
        ],
        'graficos': [
            {
                'titulo': 'Idade média da frota (2001–2024)',
                'html': figura_para_html(
                    historico_idade_media_da_frota.get_historico_idade_media_da_frota()
                ),
                'cols': 12,
                'csv': reverse('exportar_csv', args=['fdo_stco_idade_media_frota']),
            },
            {
                'titulo': 'Ônibus novos adquiridos por ano',
                'html': figura_para_html(
                    aquisicoes_onibus_novos_por_ano.get_grafico_aquisicoes_onibus_novos_por_ano()
                ),
                'cols': 6,
                'csv': reverse('exportar_csv', args=['fdo_stco_veiculos_novos_por_ano']),
            },
            {
                'titulo': 'Aquisições de novos por mês',
                'html': figura_para_html(
                    aquisicoes_onibus_novos_por_mes.get_aquisicoes_onibus_novos_por_mes()
                ),
                'cols': 6,
                'csv': reverse('exportar_csv', args=['fdo_stco_aquisicoes_onibus_por_mes']),
            },
            {
                'titulo': 'Aquisições de usados por mês',
                'html': figura_para_html(
                    aquisicoes_onibus_usados_por_mes.get_aquisicoes_onibus_usados_por_mes()
                ),
                'cols': 12,
                'csv': reverse('exportar_csv', args=['fdo_stco_aquisicoes_onibus_por_mes']),
            },
        ],
        'fontes': FONTES.get('renovacao-da-frota', ''),
    }