import json
import os

CHAVES_OBRIGATORIAS = [
    "arquivo_historico",
    "arquivo_consultas",
    "pasta_saida",
    "quantidade_esperada",
    "taxa_alarmes_falsos_percentual",
    "intervalo_monitoramento"
]

# === Função que lê o arquivo de configuração e valida os parâmetros ===
def ler_configuracao(caminho):
    with open(caminho, "r", encoding="utf-8-sig") as arquivo:
        configuracao = json.load(arquivo)

    for chave in CHAVES_OBRIGATORIAS:
        if chave not in configuracao:
            raise ValueError(f"O arquivo de configuração não possui o parâmetro '{chave}'.")

    if configuracao["quantidade_esperada"] < 1:
        raise ValueError("A quantidade esperada de registros deve ser positiva.")
    if configuracao["taxa_alarmes_falsos_percentual"] <= 0 or configuracao["taxa_alarmes_falsos_percentual"] >= 100:
        raise ValueError("A taxa de alarmes falsos deve ser maior que 0% e menor que 100%.")
    if configuracao["intervalo_monitoramento"] < 1:
        raise ValueError("O intervalo de monitoramento deve ser positivo.")

    pasta_projeto = os.path.dirname(os.path.abspath(caminho))
    for chave in ["arquivo_historico", "arquivo_consultas", "pasta_saida"]:
        configuracao[chave] = os.path.join(pasta_projeto, configuracao[chave])

    return configuracao

# === Função que lê os identificadores de um arquivo, um por vez ===
def ler_identificadores(caminho):
    with open(caminho, "r", encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            identificador = linha.strip()
            if identificador != "":
                yield identificador # --> O yield adiciona por demanda

# === Função que conta quantos identificadores existem em um arquivo ===
def contar_identificadores(caminho):
    quantidade = 0
    for identificador in ler_identificadores(caminho):
        quantidade += 1

    return quantidade

# === Função que grava uma nova quantidade esperada no arquivo de configuração ===
def atualizar_quantidade_esperada(caminho, quantidade):
    with open(caminho, "r", encoding="utf-8-sig") as arquivo:
        configuracao = json.load(arquivo)

    configuracao["quantidade_esperada"] = quantidade

    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(configuracao, arquivo, indent=4, ensure_ascii=False)
        arquivo.write("\n")

# === Função que valida se o identificador digitado está no formato USR-XXXXXXXX ===
def validar_identificador(identificador):
    if identificador == "":
        raise ValueError("Digite um identificador. Exemplo: USR-8F31A92C")
    if len(identificador) != 12 or not identificador.startswith("USR-"):
        raise ValueError("O identificador deve estar no formato USR-XXXXXXXX. Exemplo: USR-8F31A92C")

    for caractere in identificador[4:]:
        if caractere not in "0123456789ABCDEF":
            raise ValueError("Depois de 'USR-' devem vir 8 caracteres hexadecimais (0 a 9 e A a F).")
