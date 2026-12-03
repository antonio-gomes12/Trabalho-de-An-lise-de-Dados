"""
Funções de dados reutilizadas ao longo do projeto:
- verificar_dados_brutos: garante que o ficheiro original não foi alterado (SHA-256);
- agregar_diario: Parte III (o resultado df_diario é usado também na pergunta livre e na figura-síntese);
- indicadores_diarios / detetar_dias_inativos / periodos_consecutivos / mascara_periodos: pergunta livre
  (periodos_consecutivos é chamada 3 vezes: episódios, sensibilidade e fiabilidade).
"""
import hashlib

import numpy as np
import pandas as pd

SHA256_DADOS_BRUTOS = '4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7'


def verificar_dados_brutos(caminho, sha256_esperado=SHA256_DADOS_BRUTOS):
    """Confirma (só leitura) que o ficheiro bruto é exatamente o publicado pela UCI."""
    h = hashlib.sha256()
    with open(caminho, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    assert h.hexdigest() == sha256_esperado, (
        f"Erro: o ficheiro {caminho} não corresponde ao original da UCI (SHA-256 diferente).")
    return h.hexdigest()


def agregar_diario(df, cobertura_minima=0.9):
    """
    Agrega as leituras ao minuto em totais diários a partir dos dados BRUTOS (df_janela).
    - Energia diária (kWh) = potência ativa média do dia (kW) x 24 h.
      Usar a média dos minutos válidos (e não a soma) corrige automaticamente lacunas curtas.
    - Submedições: Wh por minuto -> média x 1440 / 1000 = kWh/dia.
    - Dias com cobertura < `cobertura_minima` (90%) ficam a NaN: o total desses dias seria
      sobretudo inventado e não deve servir nem de alvo nem de lag.
    NOTA: não se usa df_janela_limpo porque a imputação da Parte I usa as 5 semanas
    POSTERIORES (shift negativo) -> introduziria informação do futuro nas variáveis.
    """
    minutos_validos = df['Global_active_power'].resample('D').count()
    cobertura = minutos_validos / 1440

    diario = pd.DataFrame({
        'energia_kwh': df['Global_active_power'].resample('D').mean() * 24,
        'sub1_kwh': df['Sub_metering_1'].resample('D').mean() * 1440 / 1000,
        'sub2_kwh': df['Sub_metering_2'].resample('D').mean() * 1440 / 1000,
        'sub3_kwh': df['Sub_metering_3'].resample('D').mean() * 1440 / 1000,
        'reativa_kw': df['Global_reactive_power'].resample('D').mean(),
        'tensao_v': df['Voltage'].resample('D').mean(),
    })

    # Energia consumida entre as 18h e as 24h (janela de pico noturno identificada na Parte II)
    gap_noite = df['Global_active_power'][df.index.hour >= 18]
    diario['energia_noite_kwh'] = gap_noite.resample('D').mean().reindex(diario.index) * 6

    diario['cobertura'] = cobertura
    diario.loc[cobertura < cobertura_minima, diario.columns.drop('cobertura')] = np.nan
    return diario


def indicadores_diarios(df, diario):
    """
    Indicadores de ocupação por dia (só usam dados do próprio dia):
    - energia_kwh, cozinha_kwh (sub1), lavandaria_kwh (sub2), aqs_ac_kwh (sub3);
    - desvio_horario_kw: desvio-padrão das 24 médias horárias (perfil plano -> ninguém liga/desliga nada);
    - base_kw: percentil 5 da potência ao minuto (consumo "sempre ligado": frigorífico, standby).
    Dias sem cobertura suficiente (NaN em `diario`) ficam a NaN.
    """
    gap = df['Global_active_power']
    horario = gap.resample('h').mean()
    valido = diario['energia_kwh'].notna()
    ind = pd.DataFrame({
        'energia_kwh': diario['energia_kwh'],
        'cozinha_kwh': diario['sub1_kwh'],
        'lavandaria_kwh': diario['sub2_kwh'],
        'aqs_ac_kwh': diario['sub3_kwh'],
        'desvio_horario_kw': horario.resample('D').std().reindex(diario.index),
        'base_kw': gap.resample('D').quantile(0.05).reindex(diario.index),
    })
    ind.loc[~valido, ['desvio_horario_kw', 'base_kw']] = np.nan
    return ind


def detetar_dias_inativos(ind, limiar_cozinha_kwh=0.05, limiar_desvio_kw=0.3):
    """
    Regra interpretável de "dia sem atividade humana":
    cozinha (forno, máquina da loiça, micro-ondas) praticamente a zero E perfil horário plano.
    Devolve uma série booleana (NaN -> False).
    """
    regra = (ind['cozinha_kwh'] < limiar_cozinha_kwh) & (ind['desvio_horario_kw'] < limiar_desvio_kw)
    return regra.fillna(False).astype(bool)


def periodos_consecutivos(mascara):
    """
    Converte uma série booleana diária em períodos contínuos de True.
    Devolve um DataFrame com inicio, fim e n_dias (um período por linha).
    """
    mascara = mascara.fillna(False).astype(bool)
    grupo = (mascara != mascara.shift()).cumsum()
    linhas = []
    for _, s in mascara.groupby(grupo):
        if s.iloc[0]:
            linhas.append({'inicio': s.index[0], 'fim': s.index[-1], 'n_dias': len(s)})
    return pd.DataFrame(linhas, columns=['inicio', 'fim', 'n_dias'])


def mascara_periodos(indice, periodos):
    """Série booleana sobre `indice` (diário) com True dentro de cada (inicio, fim) — extremos incluídos."""
    m = pd.Series(False, index=indice)
    for inicio, fim in periodos:
        m.loc[pd.Timestamp(inicio):pd.Timestamp(fim)] = True
    return m
