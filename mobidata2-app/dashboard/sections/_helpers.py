def figura_para_html(fig):
    """Converte Figure Plotly em HTML. Retorna aviso se fig for None."""
    if fig is None:
        return '<p class="text-muted fst-italic py-4 text-center">Sem dados disponíveis.</p>'
    return fig.to_html(full_html=False, include_plotlyjs=False)