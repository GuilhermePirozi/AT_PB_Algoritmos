# === Função que lê o arquivo de entrada e retorna os dados necessários para o processamento ===
def ler_txt(caminho):
    conexoes_municipios = []
    custo_total = 0

    with open(caminho, "r", encoding="utf-8-sig") as arquivo:
        campos = arquivo.readline().split()
        
        if len(campos) != 2:
            raise ValueError("A primeira linha deve conter N e M.")

        n = int(campos[0])
        m = int(campos[1])
        
        if n < 1 or m < 0:
            raise ValueError("N deve ser positivo e M não pode ser negativo.")

        for i in range(m):
            campos = arquivo.readline().split()
            
            if len(campos) != 3:
                raise ValueError(f"A linha {i + 2} deve conter A, B e C.")

            municipio_1 = int(campos[0])
            municipio_2 = int(campos[1])
            custo = int(campos[2])
            
            if (municipio_1 < 1 or municipio_1 > n) or (municipio_2 < 1 or municipio_2 > n): 
                raise ValueError(f"Município inválido na linha {i + 2}.")
            
            if custo <= 0:
                raise ValueError(f"O custo na linha {i + 2} deve ser positivo.")

            conexoes_municipios.append((custo, municipio_1, municipio_2))
            custo_total += custo

        for linha in arquivo:
            if linha.strip() != "":
                raise ValueError("O arquivo possui mais conexões do que M informa.")

    return n, conexoes_municipios, custo_total
