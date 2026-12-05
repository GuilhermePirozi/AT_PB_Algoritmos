import os
import time

from entrada import ler_txt
from grupos import is_conectados
from kruskal import selecionar_conexoes
from relatorios import gerar_relatorio

# === Função principal que executa a aplicação ===
def executar_aplicacao(caminho_rede, caminho_saida):
    inicio = time.perf_counter()
    municipios, conexoes, custo_disponivel = ler_txt(caminho_rede)
    caminho_historico = os.path.join(caminho_saida, "historico.txt")
    caminho_relatorio = os.path.join(caminho_saida, "relatorio.txt")
    
    pai, selecionadas, custo_total, quantidade_grupos = selecionar_conexoes(municipios, conexoes, caminho_historico)

    disponiveis = len(conexoes)
    descartadas = len(conexoes) - len(selecionadas)
    
    gerar_relatorio(municipios, disponiveis, selecionadas, descartadas, custo_disponivel, custo_total, quantidade_grupos, pai, caminho_relatorio)

    tempo_execucao = time.perf_counter() - inicio
    tempo_formatado = f"{tempo_execucao:.6f}".replace(".", ",")
    with open(caminho_relatorio, "a", encoding="utf-8") as arquivo:
        arquivo.write(f"\nTempo de execução: {tempo_formatado} segundos\n")
    
    return pai, len(selecionadas), custo_total, descartadas, quantidade_grupos

# === Função que permite ao usuário consultar se dois municípios estão conectados ===
def consultar_municipios(pai):
    while True:
        try:
            entrada = input("\nDigite dois municípios para consultar (ou 0 para sair): ").strip()
        except EOFError:
            break

        if entrada == "0":
            break

        campos = entrada.split()
        if len(campos) != 2:
            print("Digite dois números separados por espaço. Exemplo: 1 7")
            continue

        try:
            a = int(campos[0])
            b = int(campos[1])
            if is_conectados(pai, a, b):
                print("Os municípios estão conectados!")
            else:
                print("Os municípios não estão conectados!")
        except ValueError as erro:
            print(f"Consulta inválida: {erro}")

# === Função principal que inicia a aplicação e faz as validações necessarias ===
def main():
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
    caminho_rede = os.path.join(pasta, "rede.txt")

    try:
        pai, quantidade_selecionadas, custo_total, descartadas, quantidade_grupos = executar_aplicacao(caminho_rede, pasta)
    except (OSError, ValueError) as erro:
        print(f"Erro: {erro}")
        return 1

    with open(os.path.join(pasta, "relatorio.txt"), "r", encoding="utf-8") as arquivo:
        print(arquivo.read())
    print(f"Relatório e histórico salvos em: {pasta}")
    consultar_municipios(pai)
    
    return 0

if __name__ == "__main__":
    main()
