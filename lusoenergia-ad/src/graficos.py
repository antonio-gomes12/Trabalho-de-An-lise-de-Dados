"""Utilitários de gráficos reutilizados na pergunta livre e na figura-síntese."""
import matplotlib.dates as mdates
import pandas as pd


def formatar_eixo(ax, titulo, xlabel, ylabel, ylim_zero=True, grelha='both', tamanho_titulo=12):
    """Aplica o estilo comum do projeto: título-afirmação, unidades nos eixos, grelha leve e y a partir de 0."""
    ax.set_title(titulo, fontsize=tamanho_titulo, fontweight='bold')
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if ylim_zero:
        ax.set_ylim(bottom=0)
    ax.grid(True, axis=grelha, alpha=0.25)
    return ax


def sombrear_periodos(ax, periodos, cor, rotulo=None, alpha=0.25, zorder=0):
    """
    Sombreia períodos (inicio, fim) num eixo temporal diário. O fim é incluído (soma 1 dia).
    Só o primeiro período leva rótulo, para não repetir a legenda.
    """
    for i, (inicio, fim) in enumerate(periodos):
        ax.axvspan(inicio, fim + pd.Timedelta(days=1), color=cor, alpha=alpha,
                   lw=0, zorder=zorder, label=rotulo if i == 0 else None)
    return ax


def eixo_mensal(ax, formato='%b %Y'):
    """Marcas mensais legíveis num eixo de datas."""
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter(formato))
    return ax
