from dashboard.models import CategoriasGratuidade

import pandas # type: ignore
import plotly.express as plotxp # type: ignore


def get_categorias_gratuidade():
    queryset = CategoriasGratuidade.objects.all().order_by('ano')

    if not queryset.exists():
        return None

    df = pandas.DataFrame(list(queryset.values('ano', 'categoria', 'quantidade')))

    fig = plotxp.line(
        df,
        x='ano',
        y='quantidade',
        color='categoria',
        markers=True,
        title='Categorias Predominantes no Benefício da Gratuidade (2018–2025)',
        labels={
            'ano': 'Ano',
            'quantidade': 'Quantidade de passageiros',
            'categoria': 'Categoria',
        },
    )

    fig.update_layout(
        xaxis_title='Ano',
        yaxis_title='Quantidade de passageiros',
        xaxis=dict(tickmode='linear', dtick=1),
        legend_title='Categoria',
        hovermode='x unified',
        template='plotly_white',
    )

    return fig
