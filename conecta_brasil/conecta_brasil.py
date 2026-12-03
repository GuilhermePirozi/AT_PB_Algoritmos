import os
import time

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

# === Funções de União e Busca para o algoritmo de Kruskal ===
def encontrar_grupo(pai, municipio):
    while pai[municipio] != municipio:
        pai[municipio] = pai[pai[municipio]]
        municipio = pai[municipio]
        
    return municipio

# === Função que une dois grupos de municípios ===
def unir_grupos(pai, tamanho, a, b):
    grupo_1 = encontrar_grupo(pai, a)
    grupo_2 = encontrar_grupo(pai, b)

    if grupo_1 == grupo_2:
        return False

    if tamanho[grupo_1] < tamanho[grupo_2]:
        grupo_1, grupo_2 = grupo_2, grupo_1

    pai[grupo_2] = grupo_1
    tamanho[grupo_1] += tamanho[grupo_2]
    
    return True

# === Função que verifica se dois municípios estão conectados ===
def is_conectados(pai, a, b):
    if a < 1 or a >= len(pai) or b < 1 or b >= len(pai):
        raise ValueError("Os municípios devem estar entre 1 e N.")
    
    return encontrar_grupo(pai, a) == encontrar_grupo(pai, b)

# === Função que lista os grupos de municípios ===
def listar_grupos(pai):
    grupos = {}
    for municipio in range(1, len(pai)):
        grupo = encontrar_grupo(pai, municipio)
        if grupo not in grupos:
            grupos[grupo] = []
        grupos[grupo].append(municipio)
    return grupos

# === Função que seleciona as conexões usando o algoritmo de Kruskal e registra o histórico ===
def selecionar_conexoes(n, conexoes, caminho_historico):
    pai = list(range(n + 1))
    tamanho = [1] * (n + 1)
    selecionadas = []
    custo_total = 0
    quantidade_grupos = n

    conexoes.sort()

    with open(caminho_historico, "w", encoding="utf-8") as historico:
        for custo, a, b in conexoes:
            grupo_a = encontrar_grupo(pai, a)
            grupo_b = encontrar_grupo(pai, b)

            if unir_grupos(pai, tamanho, a, b):
                selecionadas.append((custo, a, b))
                custo_total += custo
                quantidade_grupos -= 1

                historico.write(f"Conexão: {a} - {b}\n")
                historico.write(f"Custo: {custo}\n")
                historico.write(f"Grupos unidos (representantes anteriores): {grupo_a} e {grupo_b}\n")
                grupo_final = encontrar_grupo(pai, a)
                historico.write(f"Representante após a união: {grupo_final}\n")
                historico.write(f"Grupos independentes restantes: {quantidade_grupos}\n\n")

    return pai, selecionadas, custo_total, quantidade_grupos

# === Função que gera o relatório final ===
def gerar_relatorio(municipios, disponiveis, selecionadas, descartadas, custo_disponivel, custo_total, quantidade_grupos, pai, caminho):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write("=== CONECTA BRASIL ===\n\n")
        arquivo.write(f"Municípios analisados: {municipios}\n")
        arquivo.write(f"Conexões disponíveis: {disponiveis}\n\n")
        arquivo.write("Conexões selecionadas:\n\n")

        for custo, a, b in selecionadas:
            arquivo.write(f"{a} - {b} | Custo: {custo}\n")

        arquivo.write("\n------------------------------\n\n")
        arquivo.write(f"Total de conexões: {len(selecionadas)}\n")
        arquivo.write(f"Conexões descartadas: {descartadas}\n")
        arquivo.write(f"Custo de todas as conexões: {custo_disponivel}\n\n")

        if quantidade_grupos == 1:
            economia = custo_disponivel - custo_total
            percentual = 0
            if custo_disponivel > 0:
                percentual = economia / custo_disponivel * 100
            percentual_formatado = f"{percentual:.2f}".replace(".", ",")

            arquivo.write(f"Custo total: {custo_total}\n")
            arquivo.write(f"Economia obtida: {economia}\n")
            arquivo.write(f"Economia percentual: {percentual_formatado}%\n\n")
            arquivo.write("Situação: REDE COMPLETAMENTE CONECTADA\n")
        else:
            arquivo.write(f"Custo da infraestrutura parcial: {custo_total}\n\n")
            arquivo.write("Situação: PROJETO INVIÁVEL — REDE DESCONECTADA\n")
            arquivo.write("Não é possível interligar todos os municípios com as conexões disponíveis.\n")
            arquivo.write("Grupos que permaneceram isolados:\n")
            grupos = listar_grupos(pai)
            for representante in grupos:
                arquivo.write(f"Grupo {representante}: {grupos[representante]}\n")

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

    # O tempo inclui a leitura, a seleção, o histórico e a geração do relatório.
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
