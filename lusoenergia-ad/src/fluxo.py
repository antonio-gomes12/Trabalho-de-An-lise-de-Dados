"""
Processamento incremental do fluxo de leituras (Parte IV).
Reutilizado em: 4.1 (replay), 4.2a (ADWIN, 3 granularidades), 4.2b (alarmes) e pergunta livre.
"""
from collections import deque

import numpy as np
import pandas as pd


class EstatisticaWelford:
    """Média e variância globais atualizadas leitura a leitura (algoritmo de Welford, O(1) memória)."""

    def __init__(self):
        self.n = 0
        self.media = 0.0
        self.M2 = 0.0

    def atualizar(self, x):
        self.n += 1
        delta = x - self.media
        self.media += delta / self.n
        self.M2 += delta * (x - self.media)

    @property
    def variancia(self):
        return self.M2 / (self.n - 1) if self.n > 1 else np.nan

    @property
    def desvio(self):
        return np.sqrt(self.variancia)


class JanelaDeslizante:
    """
    Janela deslizante TEMPORAL (últimos `minutos`), com média/variância mantidas por
    Welford com inserção e remoção. É temporal e não por contagem: se faltarem leituras,
    a janela continua a representar os últimos 60 min reais e não "as últimas 60 leituras".
    """

    def __init__(self, minutos=60):
        self.duracao = pd.Timedelta(minutes=minutos)
        self.buffer = deque()
        self.n = 0
        self.media = 0.0
        self.M2 = 0.0

    def _remover(self, x):
        if self.n == 1:
            self.n, self.media, self.M2 = 0, 0.0, 0.0
            return
        delta = x - self.media
        self.n -= 1
        self.media -= delta / self.n
        self.M2 = max(self.M2 - delta * (x - self.media), 0.0)

    def atualizar(self, ts, x):
        self.buffer.append((ts, x))
        self.n += 1
        delta = x - self.media
        self.media += delta / self.n
        self.M2 += delta * (x - self.media)
        limite = ts - self.duracao
        while self.buffer and self.buffer[0][0] <= limite:
            _, x_antigo = self.buffer.popleft()
            self._remover(x_antigo)

    @property
    def desvio(self):
        return np.sqrt(self.M2 / (self.n - 1)) if self.n > 1 else np.nan


class EWMA:
    """Média móvel exponencial: m_t = alpha * x_t + (1 - alpha) * m_{t-1}."""

    def __init__(self, alpha):
        self.alpha = alpha
        self.valor = None

    def atualizar(self, x):
        self.valor = x if self.valor is None else self.alpha * x + (1 - self.alpha) * self.valor
        return self.valor


def fluxo_leituras(df, var='Global_active_power'):
    """Simula o fluxo: entrega UMA leitura de cada vez (timestamp, valor), por ordem cronológica."""
    for ts, x in zip(df.index, df[var].to_numpy()):
        yield ts, x


def agregador_fluxo(fluxo, freq='15min'):
    """
    Agrega o fluxo em blocos (15 min, 1 h, 1 dia) SEM olhar para o futuro: acumula soma/contagem
    e emite (início_do_bloco, média_kW) quando chega a primeira leitura do bloco seguinte.
    Leituras em falta são ignoradas; blocos sem leituras simplesmente não são emitidos.
    """
    passo_ns = pd.Timedelta(freq).value          # floor em inteiros (ns): muito mais rápido do que ts.floor()
    bloco_atual, soma, n = None, 0.0, 0
    for ts, x in fluxo:
        if np.isnan(x):
            continue
        bloco = ts.value - ts.value % passo_ns
        if bloco_atual is not None and bloco != bloco_atual:
            yield pd.Timestamp(bloco_atual), soma / n
            soma, n = 0.0, 0
        bloco_atual = bloco
        soma += x
        n += 1
    if n > 0:
        yield pd.Timestamp(bloco_atual), soma / n
