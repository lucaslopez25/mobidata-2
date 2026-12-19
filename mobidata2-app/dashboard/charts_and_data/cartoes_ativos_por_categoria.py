from dashboard.models import CartoesAtivosPorCategoria

import pandas # type: ignore
import plotly.express as plotxp # type: ignore


def get_cartoes_ativos_por_categoria():
    queryset = CartoesAtivosPorCategoria.objects.all().order_by('quantidade')

    if not queryset.exists():
        return None

    df = pandas.DataFrame(list(queryset.values('ano', 'categoria', 'quantidade')))
    df['quantidade_fmt'] = df['quantidade'].apply(lambda x: f"{int(x):,}".replace(',', '.'))

    total = f"{int(df['quantidade'].sum()):,}".replace(',', '.')
    anos = df['ano'].dropna().unique()
    ano_label = f" ({int(anos[0])})" if len(anos) == 1 else ""

    fig = plotxp.bar(
        df,
        x='quantidade',
        y='categoria',
        orientation='h',
        text='quantidade_fmt',
        title=f"Cartões Ativos por Categoria{ano_label} — Total: {total}",
        labels={
            'quantidade': 'Cartões ativos',
            'categoria': 'Categoria',
        },
        height=450,
    )
    fig.update_traces(textposition='outside', marker_color='#2c3e50')
    fig.update_layout(
        xaxis_title='Quantidade de cartões',
        yaxis_title='Categoria',
        template='plotly_white',
    )

    return fig
