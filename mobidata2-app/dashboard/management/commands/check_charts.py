# dashboard/management/commands/check_charts.py
import importlib
import traceback
from django.core.management.base import BaseCommand


CHARTS = [
    # (módulo, função)
    ('historico_idade_media_da_frota', 'get_historico_idade_media_da_frota'),
    ('aquisicoes_onibus_novos_por_ano', 'get_grafico_aquisicoes_onibus_novos_por_ano'),
    ('aquisicoes_onibus_novos_por_mes', 'get_aquisicoes_onibus_novos_por_mes'),
    ('aquisicoes_onibus_usados_por_mes', 'get_aquisicoes_onibus_usados_por_mes'),
    ('comparativo_frota_operante_frota_total', 'get_comparativo_frota_operante_frota_total'),
    ('frota_operante', 'get_frota_operante'),
    ('frota_total', 'get_frota_total'),
    ('historico_linhas_regulares', 'get_historico_linhas_regulares'),
    ('comparativo_corredores_de_onibus', 'get_comparativo_corredores_de_onibus'),
    ('historico_pax_transportados', 'get_historico_pax_transportados'),
    ('demanda_pax_pagamento', 'get_demanda_pax_pagamento'),
    ('demanda_pax_integracao', 'get_demanda_pax_integracao'),
    ('historico_km_percorridos', 'get_historico_km_percorridos'),
    ('climatizacao_frota_total', 'get_climatizacao_frota_total'),
    ('climatizacao_frota_por_consorcio', 'get_climatizacao_frota_por_consorcio'),
    ('receitas_por_concessionaria', 'get_receitas_por_concessionaria'),
    ('metro_pax_transportados_por_ano', 'get_metro_pax_transportados_por_ano'),
    ('metro_pax_transportados_por_mes', 'get_metro_pax_transportados_por_mes'),
    ('demanda_pax_stec', 'get_demanda_pax_stec'),
    ('assaltos_por_viagem', 'get_assaltos_por_viagem'),
]


class Command(BaseCommand):
    help = "Roda todos os gráficos e reporta quais quebram."

    def handle(self, *args, **opts):
        ok, warn, fail = [], [], []
        for module_name, func_name in CHARTS:
            try:
                mod = importlib.import_module(f'dashboard.charts_and_data.{module_name}')
                func = getattr(mod, func_name)
                fig = func()
                if fig is None:
                    warn.append(module_name)
                    self.stdout.write(self.style.WARNING(f'  ! {module_name}: retornou None'))
                else:
                    ok.append(module_name)
                    self.stdout.write(self.style.SUCCESS(f'  ok {module_name}'))
            except Exception as e:
                fail.append((module_name, e))
                self.stdout.write(self.style.ERROR(
                    f'  X {module_name}: {type(e).__name__}: {e}'
                ))

        self.stdout.write('')
        self.stdout.write(f'OK: {len(ok)}  |  Warnings: {len(warn)}  |  Falhas: {len(fail)}')
        for name, e in fail:
            self.stdout.write(self.style.ERROR(f'\n--- {name} ---'))
            traceback.print_exception(type(e), e, e.__traceback__)