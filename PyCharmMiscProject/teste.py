import pandas as pd
import numpy as np
import re
import os


# --- Funções de Normalização e Cálculo ---

def normalizar_nome(nome):
    """Remove acentos, converte para minúsculas e remove caracteres especiais/espaços, mantendo apenas letras."""
    if pd.isna(nome):
        return nome

    nome = str(nome).lower()

    # Substituição manual de caracteres acentuados
    acentos = {
        'á': 'a', 'à': 'a', 'ã': 'a', 'â': 'a',
        'é': 'e', 'ê': 'e',
        'í': 'i',
        'ó': 'o', 'õ': 'o', 'ô': 'o',
        'ú': 'u', 'ü': 'u',
        'ç': 'c'
    }
    for char, replacement in acentos.items():
        nome = nome.replace(char, replacement)

    # Remover tudo que não for letra, incluindo espaços e parênteses
    nome = re.sub(r'[^a-z]', '', nome)

    return nome


def calcular_pontos(resultado):
    """Converte o resultado do jogo (V, E, D) em pontos (3, 1, 0)."""
    if resultado == 'V':
        return 3
    elif resultado == 'E':
        return 1
    elif resultado == 'D':
        return 0
    return 0


def calcular_gols_por_periodo(file_path, time_alvo_exibicao):
    """Calcula os gols feitos e sofridos para um time alvo nos períodos."""
    df = pd.read_csv(file_path)

    df.rename(columns={
        'Oponente': 'Adversario',
        'GC_x': 'Gols_Contra_Jogo',
        'GP': 'Gols_Pro_Jogo',
        'Time': 'Time_Jogo',
        'Resultado': 'Resultado_Jogo'
    }, inplace=True)

    df['Rodada'] = df['Rodada'].astype(str).str.replace('Rodada da semana ', '', regex=False).astype(int)

    df['Time_Normalizado'] = df['Time_Jogo'].apply(normalizar_nome)
    df['Adversario_Normalizado'] = df['Adversario'].apply(normalizar_nome)

    time_alvo_normalizado = normalizar_nome(time_alvo_exibicao)

    # Ajuste para o Botafogo, que está como 'Botafogo (RJ)' no CSV
    if time_alvo_exibicao == 'Botafogo':
        time_alvo_normalizado_csv = 'botafogorj'
    else:
        time_alvo_normalizado_csv = time_alvo_normalizado

    df_final_jogos = pd.DataFrame()

    # Jogos onde o time é o 'Time'
    df_time = df[df['Time_Normalizado'] == time_alvo_normalizado_csv].copy()
    if not df_time.empty:
        df_time['Time_Alvo'] = time_alvo_exibicao
        df_time['Gols_Feitos'] = df_time['Gols_Pro_Jogo'].astype(int)
        df_time['Gols_Sofridos'] = df_time['Gols_Contra_Jogo'].astype(int)
        df_final_jogos = pd.concat([df_final_jogos, df_time])

    # Jogos onde o time é o 'Adversario'
    df_adversario = df[df['Adversario_Normalizado'] == time_alvo_normalizado_csv].copy()
    if not df_adversario.empty:
        df_adversario['Time_Alvo'] = time_alvo_exibicao
        df_adversario['Gols_Feitos'] = df_adversario['Gols_Contra_Jogo'].astype(int)
        df_adversario['Gols_Sofridos'] = df_adversario['Gols_Pro_Jogo'].astype(int)
        df_final_jogos = pd.concat([df_final_jogos, df_adversario])

    df_final_jogos.drop_duplicates(subset=['Rodada', 'Time_Alvo'], keep='first', inplace=True)
    df_final_jogos.sort_values(by='Rodada', inplace=True)

    if df_final_jogos.empty:
        return None

    # Agrupar por rodada para somar os gols
    gols_por_rodada = df_final_jogos.groupby('Rodada').agg(
        Gols_Feitos=('Gols_Feitos', 'sum'),
        Gols_Sofridos=('Gols_Sofridos', 'sum')
    ).reset_index()

    periodos = [
        (1, 12, 'Rodada 1 a 12'),
        (13, 30, 'Rodada 13 a 30'),
        (31, 38, 'Rodada 31 a 38')
    ]

    resultados_gols = []

    for start, end, nome in periodos:
        df_periodo = gols_por_rodada[(gols_por_rodada['Rodada'] >= start) & (gols_por_rodada['Rodada'] <= end)].copy()

        if not df_periodo.empty:
            gols_feitos = df_periodo['Gols_Feitos'].sum()
            gols_sofridos = df_periodo['Gols_Sofridos'].sum()

            resultados_gols.append({
                'Período': nome,
                'Gols Feitos': gols_feitos,
                'Gols Sofridos': gols_sofridos,
                'Saldo de Gols': gols_feitos - gols_sofridos
            })
        else:
            resultados_gols.append({
                'Período': nome,
                'Gols Feitos': 0,
                'Gols Sofridos': 0,
                'Saldo de Gols': 0
            })

    df_gols = pd.DataFrame(resultados_gols)

    return df_gols


if __name__ == "__main__":
    file_path = r"C:\Users\gabriel.oliveira\Desktop\trabalho\Serie A 2023.csv"

    # Tabela de Gols do Botafogo
    df_gols_botafogo = calcular_gols_por_periodo(file_path, 'Botafogo')

    if df_gols_botafogo is not None:
        print("--- Gols Feitos/Sofridos do Botafogo ---")
        print("\nResultado dos Gols:")
        print(df_gols_botafogo.to_markdown(numalign="center", stralign="center"))
    else:
        print("Erro ao calcular os gols do Botafogo.")

    print("\n" + "=" * 80 + "\n")

    # Tabela de Gols do Palmeiras
    df_gols_palmeiras = calcular_gols_por_periodo(file_path, 'Palmeiras')

    if df_gols_palmeiras is not None:
        print("--- Gols Feitos/Sofridos do Palmeiras ---")
        print("\nResultado dos Gols:")
        print(df_gols_palmeiras.to_markdown(numalign="center", stralign="center"))
    else:
        print("Erro ao calcular os gols do Palmeiras.")
