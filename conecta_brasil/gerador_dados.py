import random

# === Função que gera uma rede conectada no formato do arquivo de entrada ===
def gerar_rede(caminho, municipios, conexoes, semente):
    
    if municipios < 1 or conexoes < municipios - 1:
        raise ValueError("A rede precisa de pelo menos N - 1 conexões para conectar os municípios.")
    if municipios == 1 and conexoes > 0:
        raise ValueError("Este gerador precisa de dois municípios para criar conexões.")

    random.seed(semente)

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"{municipios} {conexoes}\n")

        for municipio in range(2, municipios + 1):
            anterior = random.randint(1, municipio - 1)
            custo = random.randint(1, 1000)
            arquivo.write(f"{anterior} {municipio} {custo}\n")

        for _ in range(conexoes - (municipios - 1)):
            municipio_1 = random.randint(1, municipios)
            municipio_2 = random.randint(1, municipios)

            while municipio_1 == municipio_2:
                municipio_2 = random.randint(1, municipios)

            custo = random.randint(1, 1000)
            arquivo.write(f"{municipio_1} {municipio_2} {custo}\n")

# === Função que gera uma rede com dois grupos conectados e um município isolado ===
def gerar_rede_desconectada(caminho):
    conexoes = [
        (1, 2, 5),
        (2, 3, 2),
        (1, 3, 9),
        (4, 5, 3),
        (5, 6, 4),
        (4, 6, 10),
        (1, 2, 5),
        (7, 7, 1)
    ]

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"7 {len(conexoes)}\n")
        for municipio_1, municipio_2, custo in conexoes:
            arquivo.write(f"{municipio_1} {municipio_2} {custo}\n")
