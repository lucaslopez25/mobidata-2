from dashboard.models import EvolucaoOfertaStco

import pandas # type: ignore
import plotly.graph_objects as go # type: ignore
from plotly.subplots import make_subplots # type: ignore


def get_evolucao_oferta_stco():
    queryset = EvolucaoOfertaStco.objects.all().order_by('ano')

    if not queryset.exists():
        return None

    df = pandas.DataFrame(list(queryset.values(
        'ano',
        'viagens',
        'pct_incremento_viagens',
        'quilometragem',
        'pct_incremento_quilometragem',
    )))
    df['viagens'] = df['viagens'].astype(float) / 1_000_000
    df['quilometragem'] = df['quilometragem'].astype(float) / 1_000_000
    df['pct_incremento_viagens'] = df['pct_incremento_viagens'].apply(
        lambda x: '-' if pandas.isna(x) else f"{int(x)}%"
    )
    df['pct_incremento_quilometragem'] = df['pct_incremento_quilometragem'].apply(
        lambda x: '-' if pandas.isna(x) else f"{int(x)}%"
    )

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=df['ano'],
            y=df['viagens'],
            name='Viagens (milhões)',
            marker_color='#2c3e50',
            customdata=df['pct_incremento_viagens'],
            hovertemplate='Ano %{x}<br>Viagens: %{y:.2f} milhões<br>Variação: %{customdata}<extra></extra>',
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=df['ano'],
            y=df['quilometragem'],
            mode='lines+markers',
            name='Quilometragem (milhões de km)',
            line=dict(color='#ea5a17', width=3),
            customdata=df['pct_incremento_quilometragem'],
            hovertemplate='Ano %{x}<br>Quilometragem: %{y:.2f} milhões de km<br>Variação: %{customdata}<extra></extra>',
        ),
        secondary_y=True,
    )

    if 2019 in df['ano'].values:
        fig.add_vline(x=2019, line_width=1, line_dash='dash', line_color='#808080')
        fig.add_annotation(
            x=2019,
            y=1,
            yref='paper',
            text='Pré-pandemia (2019)',
            showarrow=False,
            xanchor='left',
            yanchor='bottom',
        )

    fig.update_layout(
        title='Evolução da Oferta do STCO (2013–2025)',
        template='plotly_white',
        hovermode='x unified',
        legend_title='Legenda',
        height=450,
    )
    fig.update_xaxes(title_text='Ano', tickmode='linear', dtick=1)
    fig.update_yaxes(title_text='Viagens (milhões)', rangemode='tozero', secondary_y=False)
    fig.update_yaxes(
        title_text='Quilometragem (milhões de km)',
        tickformat='.0f',
        rangemode='tozero',
        secondary_y=True,
    )

    return fig
