import os

from banco import carregar_banco
from entrada import ler_configuracao, ler_identificadores
from filtro_bloom import DEFINITIVAMENTE_DESCONHECIDO, consultar_id
from gerador_dados import gerar_arquivos
from relatorios import registrar_resultado, registrar_tabela
from sentinela import executar_aplicacao

# === Função que garante que nenhum identificador do histórico é dispensado pelo filtro ===
def testar_garantia(filtro, caminho_historico):
    verificados = 0

    for identificador in ler_identificadores(caminho_historico):
        if consultar_id(filtro, identificador) == DEFINITIVAMENTE_DESCONHECIDO:
            raise ValueError(f"O identificador {identificador} do histórico foi classificado como desconhecido.")
        verificados += 1

    return verificados

# === Função principal ===
def main():
    pasta_projeto = os.path.dirname(os.path.abspath(__file__))
    configuracao = ler_configuracao(os.path.join(pasta_projeto, "config.json"))
    parametros = configuracao["gerador"]

    pasta = os.path.join(pasta_projeto, "data", "testes")
    os.makedirs(pasta, exist_ok=True)
    caminho_historico = os.path.join(pasta, "historico.txt")
    caminho_consultas = os.path.join(pasta, "consultas.txt")
    caminho_resultados = os.path.join(pasta, "resultados.txt")

    with open(caminho_resultados, "w", encoding="utf-8") as arquivo:
        arquivo.write("=== AVALIAÇÃO EXPERIMENTAL - SENTINELA CYBERSECURITY ===\n\n")
        arquivo.write(f"Dados gerados com semente {parametros['semente']}: {parametros['quantidade_historico']} registros históricos e {parametros['quantidade_consultas']} consultas.\n")
        arquivo.write(f"Cerca de {parametros['percentual_conhecidos']}% das consultas usam identificadores que estão no histórico.\n")
        arquivo.write("Carga do filtro: leitura do arquivo histórico, cálculo dos hashes e marcação dos bits.\n")
        arquivo.write("Consultas: leitura, classificação pelo filtro, verificação no SQLite e escrita da saída.\n")
        arquivo.write("O banco SQLite é criado uma única vez e usado por todos os cenários.\n")
        arquivo.write("Memória do filtro: tamanho do vetor de bits (bytearray) medido com sys.getsizeof.\n")
        arquivo.write("Uma execução por cenário. Os tempos podem variar conforme a máquina e a carga de trabalho.\n\n")

        print("Gerando os arquivos de teste...")
        quantidade_conhecidos = gerar_arquivos( caminho_historico, caminho_consultas, parametros["quantidade_historico"], parametros["quantidade_consultas"], parametros["percentual_conhecidos"], parametros["semente"] )
        quantidade_desconhecidos = parametros["quantidade_consultas"] - quantidade_conhecidos

        print("Criando o banco SQLite...")
        conexao = carregar_banco(os.path.join(pasta, "historico.db"), caminho_historico)

        resultados = []
        for experimento in configuracao["experimentos"]:
            nome = experimento["nome"]
            pasta_cenario = os.path.join(pasta, nome)

            print(f"Executando o cenário {nome}...")
            filtro, conexao, metricas = executar_aplicacao(
                caminho_historico,
                caminho_consultas,
                pasta_cenario,
                experimento["quantidade_esperada"],
                experimento["taxa_alarmes_falsos_percentual"] / 100,
                configuracao["intervalo_monitoramento"],
                conexao
            )

            if metricas["encontrados"] != quantidade_conhecidos or metricas["realmente_desconhecidos"] != quantidade_desconhecidos:
                raise ValueError(f"O cenário {nome} não classificou corretamente os identificadores conhecidos.")

            verificados = testar_garantia(filtro, caminho_historico)
            print(f"Cenário {nome} concluído: {verificados} registros históricos confirmados e {metricas['alarmes_falsos']} alarmes falsos.")

            registrar_resultado(arquivo, nome, metricas)
            resultados.append((nome, metricas))
            del filtro

        conexao.close()
        registrar_tabela(arquivo, resultados)

        arquivo.write("=== TESTES ===\n\n")
        arquivo.write(f"Garantia (RF06): APROVADO - em todos os cenários, os {parametros['quantidade_historico']} registros históricos foram classificados como POSSIVELMENTE_CONHECIDO.\n")
        arquivo.write(f"Verificação definitiva: APROVADO - em todos os cenários, os {quantidade_conhecidos} identificadores conhecidos das consultas foram ENCONTRADOS.\n")

    print("\nTodos os testes de correção passaram.")
    print(f"\nResultados salvos em: {caminho_resultados}")

if __name__ == "__main__":
    main()
