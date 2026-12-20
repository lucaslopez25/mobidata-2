from dashboard.models import DomingoEMeia

import pandas # type: ignore
import plotly.graph_objects as go # type: ignore
from plotly.subplots import make_subplots # type: ignore


def get_domingo_e_meia():
    queryset = DomingoEMeia.objects.all().order_by('ano', 'mes')

    if not queryset.exists():
        return None

    df = pandas.DataFrame(list(queryset.values('ano', 'mes', 'demanda', 'pct_demanda_total')))
    df['demanda'] = df['demanda'].astype(float)
    df['pct_demanda_total'] = df['pct_demanda_total'].astype(float)
    df['mes_str'] = df['mes'].apply(lambda x: f"{x:02d}")
    df['periodo'] = df['ano'].astype(str) + '-' + df['mes_str']

    total_demanda = f"{df['demanda'].sum():,.0f}".replace(',', '.')

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=df['periodo'],
            y=df['demanda'],
            name='Passageiros (Domingo é Meia)',
            marker_color='#2c3e50',
            hovertemplate='%{x}<br>Passageiros: %{y:,.0f}<extra></extra>',
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=df['periodo'],
            y=df['pct_demanda_total'],
            mode='lines+markers',
            name='% da demanda total',
            line=dict(color='#ea5a17', width=3),
            hovertemplate='%{x}<br>% da demanda total: %{y:.1f}%<extra></extra>',
        ),
        secondary_y=True,
    )

    fig.update_layout(
        title=f"Domingo é Meia: Passageiros por Mês (Total: {total_demanda})",
        template='plotly_white',
        hovermode='x unified',
        legend_title='Legenda',
        height=450,
    )
    fig.update_xaxes(title_text='Período (Ano-Mês)')
    fig.update_yaxes(title_text='Passageiros', rangemode='tozero', secondary_y=False)
    fig.update_yaxes(
        title_text='% da demanda total',
        ticksuffix='%',
        tickformat='.1f',
        dtick=0.5,
        range=[0, 2.8],
        secondary_y=True,
    )

    return fig
