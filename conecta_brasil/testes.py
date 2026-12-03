import os
import random
import time
import tracemalloc

from conecta_brasil import executar_aplicacao, is_conectados, listar_grupos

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

# === Executa os testes e mede o desempenho ===
def executar_testes(caminho_rede, caminho_saida):
    tracemalloc.start()
    inicio = time.perf_counter()

    try:
        pai, selecionadas, custo_total, descartadas, quantidade_grupos = executar_aplicacao(caminho_rede, caminho_saida)
        tempo_execucao = time.perf_counter() - inicio
        memoria_atual, memoria_pico = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    memoria_consumida = memoria_pico / (1024 * 1024)
    return pai, selecionadas, custo_total, descartadas, quantidade_grupos, tempo_execucao, memoria_consumida

# === Função que registra os resultados de um cenário no resumo dos experimentos ===
def registrar_resultado(arquivo, nome, municipios, disponiveis, selecionadas, custo_total, descartadas, quantidade_grupos, tempo_execucao, memoria_consumida, pai):
    tempo_formatado = f"{tempo_execucao:.6f}"
    memoria_formatada = f"{memoria_consumida:.3f}"

    arquivo.write(f"=== CENÁRIO {nome} ===\n\n")
    arquivo.write(f"Municípios analisados: {municipios}\n")
    arquivo.write(f"Conexões disponíveis: {disponiveis}\n")
    arquivo.write(f"Tempo total de processamento: {tempo_formatado} segundos\n")
    arquivo.write(f"Pico de memória Python: {memoria_formatada} MiB\n")
    arquivo.write(f"Conexões selecionadas: {selecionadas}\n")
    arquivo.write(f"Conexões descartadas: {descartadas}\n")
    arquivo.write(f"Grupos independentes restantes: {quantidade_grupos}\n")

    if quantidade_grupos == 1:
        arquivo.write(f"Custo final da infraestrutura: {custo_total}\n")
        arquivo.write("Situação: REDE COMPLETAMENTE CONECTADA\n")
    else:
        arquivo.write(f"Custo da infraestrutura parcial: {custo_total}\n")
        arquivo.write("Situação: PROJETO INVIÁVEL - REDE DESCONECTADA\n")
        arquivo.write("Grupos que permaneceram isolados:\n")
        grupos = listar_grupos(pai)
        for representante in grupos:
            arquivo.write(f"Grupo {representante}: {grupos[representante]}\n")

    arquivo.write("\n\n\n")

# === Função que testa uma rede pequena com custo mínimo conhecido ===
def testar_rede_pequena(pasta):
    conexoes = [
        (1, 2, 4),
        (2, 3, 2),
        (1, 3, 10)
    ]
    
    pasta_teste = os.path.join(pasta, "rede_pequena")
    os.makedirs(pasta_teste, exist_ok=True)
    caminho_rede = os.path.join(pasta_teste, "rede.txt")

    with open(caminho_rede, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"3 {len(conexoes)}\n")
        for municipio_1, municipio_2, custo in conexoes:
            arquivo.write(f"{municipio_1} {municipio_2} {custo}\n")

    pai, selecionadas, custo_total, descartadas, quantidade_grupos = executar_aplicacao(caminho_rede, pasta_teste)

    if custo_total != 6 or selecionadas != 2 or descartadas != 1:
        raise ValueError("A rede pequena não apresentou o custo ou a quantidade de conexões esperados.")
    if quantidade_grupos != 1 or not is_conectados(pai, 1, 3):
        raise ValueError("Os municípios da rede pequena não ficaram conectados.")

    print("Teste da rede pequena aprovado: custo 6, 2 conexões selecionadas e 1 descartada.")

# === Função que testa conexões diferentes com o mesmo custo ===
def testar_custos_iguais(pasta):
    conexoes = [
        (1, 2, 5),
        (2, 3, 5),
        (3, 4, 5),
        (4, 1, 5),
        (1, 3, 5),
    ]
    
    pasta_teste = os.path.join(pasta, "custos_iguais")
    os.makedirs(pasta_teste, exist_ok=True)
    caminho_rede = os.path.join(pasta_teste, "rede.txt")

    with open(caminho_rede, "w", encoding="utf-8") as arquivo:
        arquivo.write(f"4 {len(conexoes)}\n")
        for municipio_1, municipio_2, custo in conexoes:
            arquivo.write(f"{municipio_1} {municipio_2} {custo}\n")

    pai, selecionadas, custo_total, descartadas, quantidade_grupos = executar_aplicacao(caminho_rede, pasta_teste)

    if custo_total != 15 or selecionadas != 3 or descartadas != 2:
        raise ValueError("A rede com custos iguais não apresentou o resultado esperado.")
    if quantidade_grupos != 1:
        raise ValueError("A rede com custos iguais ficou com grupos separados.")
    for municipio in range(2, 5):
        if not is_conectados(pai, 1, municipio):
            raise ValueError("Um município da rede com custos iguais ficou desconectado.")

    print("Teste dos custos iguais aprovado: custo 15, 3 conexões selecionadas e 2 descartadas.")

# === Função principal ===
def main():
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "testes")
    os.makedirs(pasta, exist_ok=True)
    caminho_resultados = os.path.join(pasta, "resultados.txt")

    cenarios = [
        ("A", 100, 500),
        ("B", 5000, 25000),
        ("C", 50000, 250000),
        ("D", 7, 8)
    ]

    with open(caminho_resultados, "w", encoding="utf-8") as arquivo:
        arquivo.write("=== AVALIAÇÃO EXPERIMENTAL - CONECTA BRASIL ===\n\n")
        arquivo.write("Dados dos cenários A, B e C gerados com semente 42 e custos de 1 a 1000.\n")
        arquivo.write("Os pares de municípios podem se repetir com custos diferentes.\n")
        arquivo.write("Tempo: leitura, seleção e escrita do histórico e do relatório.\n")
        arquivo.write("A geração dos dados, as consultas e este resumo não entram no tempo.\n")
        arquivo.write("Uma execução por cenário, com tracemalloc ativo durante a medição.\n")
        arquivo.write("O tempo inclui a sobrecarga do monitoramento de memória.\n")
        arquivo.write("Memória: pico de alocações Python, e não a memória total do processo.\n")
        arquivo.write("Os valores podem variar conforme a máquina e a carga de trabalho.\n\n")

        testar_rede_pequena(pasta)
        testar_custos_iguais(pasta)

        for nome, municipios, conexoes in cenarios:
            pasta_cenario = os.path.join(pasta, nome)
            os.makedirs(pasta_cenario, exist_ok=True)
            caminho_rede = os.path.join(pasta_cenario, "rede.txt")

            print(f"Gerando o cenário {nome}...")
            if nome == "D":
                gerar_rede_desconectada(caminho_rede)
            else:
                gerar_rede(caminho_rede, municipios, conexoes, 42)

            pai, selecionadas, custo_total, descartadas, quantidade_grupos, tempo_execucao, memoria_consumida = executar_testes(caminho_rede, pasta_cenario)

            if nome == "D":
                grupos = listar_grupos(pai)
                if quantidade_grupos != 3 or sorted(grupos.values()) != [[1, 2, 3], [4, 5, 6], [7]]:
                    raise ValueError("O cenário desconectado não apresentou os grupos esperados.")
                if custo_total != 14 or selecionadas != 4 or descartadas != 4:
                    raise ValueError("O cenário desconectado não apresentou o custo ou a quantidade de conexões esperados.")
                if not is_conectados(pai, 1, 3) or is_conectados(pai, 1, 7):
                    raise ValueError("As consultas do cenário desconectado apresentaram resultados incorretos.")
            elif quantidade_grupos != 1 or selecionadas != municipios - 1:
                raise ValueError(f"O cenário {nome} não ficou completamente conectado.")

            registrar_resultado(arquivo, nome, municipios, conexoes, selecionadas, custo_total, descartadas, quantidade_grupos, tempo_execucao, memoria_consumida, pai)
            print(f"Cenário {nome} concluído: {selecionadas} conexões selecionadas e {quantidade_grupos} grupo(s).")
            del pai

        arquivo.write("=== TESTES ===\n\n")
        arquivo.write("Rede pequena: APROVADO - custo 6, 2 selecionadas, 1 descartada e municípios 1 e 3 conectados.\n")
        arquivo.write("Custos iguais: APROVADO - custo 15, 3 selecionadas, 2 descartadas e todos os municípios conectados.\n")
        arquivo.write("Rede desconectada: APROVADO - custo parcial 14, 4 selecionadas e 4 descartadas.\n")
        arquivo.write("Grupos confirmados: [1, 2, 3], [4, 5, 6] e [7]. Consultas: 1 e 3 conectados; 1 e 7 desconectados.\n")

    print("\nTodos os testes de correção passaram.")
    print(f"\nResultados salvos em: {caminho_resultados}")

if __name__ == "__main__":
    main()
