import os
import random

from entrada import ler_configuracao

# === Função que transforma um número em um identificador no formato USR-XXXXXXXX ===
def gerar_identificador(indice, multiplicador, deslocamento):
    valor = (indice * multiplicador + deslocamento) % (2 ** 32)
    valor = valor ^ (valor >> 16)
    valor = (valor * multiplicador) % (2 ** 32)
    return f"USR-{valor:08X}"

# === Função que gera o arquivo histórico e o arquivo de consultas ===
def gerar_arquivos(caminho_historico, caminho_consultas, quantidade_historico, quantidade_consultas, percentual_conhecidos, semente):
    if quantidade_historico < 1 or quantidade_consultas < 0:
        raise ValueError("A quantidade de registros históricos deve ser positiva e a de consultas não pode ser negativa.")
    if percentual_conhecidos < 0 or percentual_conhecidos > 100:
        raise ValueError("O percentual de identificadores conhecidos deve estar entre 0 e 100.")
    if quantidade_historico + quantidade_consultas > 2 ** 32:
        raise ValueError("O formato USR-XXXXXXXX não possui identificadores suficientes para essa quantidade.")

    gerador = random.Random(semente)
    multiplicador = gerador.randrange(1, 2 ** 32, 2)
    deslocamento = gerador.randrange(2 ** 32)

    # O histórico usa os índices de 0 até quantidade_historico - 1.
    with open(caminho_historico, "w", encoding="utf-8") as arquivo:
        for indice in range(quantidade_historico):
            arquivo.write(gerar_identificador(indice, multiplicador, deslocamento) + "\n")

    quantidade_conhecidos = 0
    proximo_desconhecido = quantidade_historico

    with open(caminho_consultas, "w", encoding="utf-8") as arquivo:
        for _ in range(quantidade_consultas):
            if gerador.random() * 100 < percentual_conhecidos:
                indice = gerador.randrange(quantidade_historico)
                quantidade_conhecidos += 1
            else:
                indice = proximo_desconhecido
                proximo_desconhecido += 1

            arquivo.write(gerar_identificador(indice, multiplicador, deslocamento) + "\n")

    return quantidade_conhecidos

# === Função principal que gera os arquivos a partir do config.json ===
def main():
    caminho_configuracao = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")

    try:
        configuracao = ler_configuracao(caminho_configuracao)
        parametros = configuracao["gerador"]
        os.makedirs(os.path.dirname(configuracao["arquivo_historico"]), exist_ok=True)
        os.makedirs(os.path.dirname(configuracao["arquivo_consultas"]), exist_ok=True)

        print("Gerando os arquivos de teste...")
        quantidade_conhecidos = gerar_arquivos(
            configuracao["arquivo_historico"],
            configuracao["arquivo_consultas"],
            parametros["quantidade_historico"],
            parametros["quantidade_consultas"],
            parametros["percentual_conhecidos"],
            parametros["semente"]
        )
    except (OSError, ValueError, KeyError) as erro:
        print(f"Erro: {erro}")
        return 1

    quantidade_desconhecidos = parametros["quantidade_consultas"] - quantidade_conhecidos
    print(f"Histórico: {parametros['quantidade_historico']} identificadores em {configuracao['arquivo_historico']}")
    print(f"Consultas: {parametros['quantidade_consultas']} identificadores em {configuracao['arquivo_consultas']}")
    print(f"Consultas conhecidas: {quantidade_conhecidos} | Consultas desconhecidas: {quantidade_desconhecidos}")

    return 0

if __name__ == "__main__":
    main()
