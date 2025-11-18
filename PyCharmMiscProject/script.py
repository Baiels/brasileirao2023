import pandas as pd

file_path = r"C:\Users\gabriel.oliveira\Desktop\trabalho\Serie A 2023.csv"

# Ler o arquivo CSV.
# O parâmetro 'header=None' é usado porque a primeira linha do seu arquivo
# parece ser o cabeçalho, mas o pandas a trata como dados se não for especificado.
# A inspeção mostrou que o delimitador é a vírgula (','), que é o padrão.
df = pd.read_csv(file_path, header=None)

# O seu arquivo tem uma coluna de índice extra na primeira posição (coluna 0).
# Esta linha remove essa coluna para que o DataFrame comece com os dados relevantes.
df = df.iloc[:, 1:]

# A primeira linha (agora a linha 0) contém os nomes das colunas.
# Vamos definir esta linha como o cabeçalho do DataFrame.
df.columns = df.iloc[0]
df = df[1:].reset_index(drop=True)

print("DataFrame criado com sucesso. Primeiras 5 linhas:")
print(df.head().to_markdown(index=False))
