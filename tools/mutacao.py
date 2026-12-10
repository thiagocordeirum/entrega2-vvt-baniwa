"""Mutation testing dos módulos de suporte.

Mede a qualidade da suíte de unidade pela segunda régua discutida na aula 12:
cobertura diz quais linhas executaram, mutação diz se a suíte *percebe* quando
elas mudam de comportamento.

Cada mutante é uma alteração pequena e plausível — um operador trocado, uma
condição afrouxada, uma chamada removida — aplicada uma de cada vez a uma cópia
temporária do projeto. A suíte roda contra cada mutante:

    MORTO  = a suíte falhou, ou seja, detectou a alteração
    VIVO   = a suíte continuou passando, ou seja, há uma lacuna

Uso, a partir da raiz do projeto:

    python tools/mutacao.py                  # roda todos os mutantes
    python tools/mutacao.py --relatorio evidencias/mutacao.txt

Pré-requisito: a suíte de unidade precisa passar no código original.
"""

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SUITE = "tests_unidade"

#: (descrição, arquivo, texto original, texto mutado)
MUTANTES = [
    # --- suporte/rotas.py ---
    ("rotas: rota desconhecida passa a ser classificada como pública",
     "suporte/rotas.py",
     "return MAPA.get(rota, INEXISTENTE)",
     "return MAPA.get(rota, PUBLICA)"),

    ("rotas: /admin exato deixa de exigir sessão",
     "suporte/rotas.py",
     'return rota == PREFIXO_PAINEL or rota.startswith(PREFIXO_PAINEL + "/")',
     'return rota.startswith(PREFIXO_PAINEL + "/")'),

    ("rotas: prefixo do painel perde a barra, alargando o casamento",
     "suporte/rotas.py",
     'return rota == PREFIXO_PAINEL or rota.startswith(PREFIXO_PAINEL + "/")',
     "return rota.startswith(PREFIXO_PAINEL)"),

    ("rotas: destino sem sessão é invertido",
     "suporte/rotas.py",
     'return "/login" if exige_sessao(rota) else rota',
     'return rota if exige_sessao(rota) else "/login"'),

    ("rotas: inventário do painel deixa de filtrar",
     "suporte/rotas.py",
     "return [rota for rota in MAPA if exige_sessao(rota)]",
     "return [rota for rota in MAPA]"),

    # --- suporte/validacao.py ---
    ("validacao: campo deixa de ignorar espaços em branco",
     "suporte/validacao.py",
     'return valor.strip() != ""',
     'return valor != ""'),

    ("validacao: valor que não é texto passa a ser aceito como preenchido",
     "suporte/validacao.py",
     """    if not isinstance(valor, str):
        return False
    return valor.strip() != \"\"""",
     """    if not isinstance(valor, str):
        return True
    return valor.strip() != \"\""""),

    ("validacao: e-mail deixa de ser aparado antes de validar",
     "suporte/validacao.py",
     "return _EMAIL.match(valor.strip()) is not None",
     "return _EMAIL.match(valor) is not None"),

    ("validacao: domínio de topo passa a aceitar uma única letra",
     "suporte/validacao.py",
     'r"\\.[A-Za-z]{2,}$"',
     'r"\\.[A-Za-z]+$"'),

    ("validacao: a lista de problemas passa a registrar os campos válidos",
     "suporte/validacao.py",
     "        if not valido:\n            problemas.append(campo)",
     "        if valido:\n            problemas.append(campo)"),

    ("validacao: formulário é dado por válido quando há problemas",
     "suporte/validacao.py",
     "return problemas_do_formulario(nome, email, assunto, mensagem) == []",
     "return problemas_do_formulario(nome, email, assunto, mensagem) != []"),
]

IGNORAR = shutil.ignore_patterns(
    ".venv", "venv", "__pycache__", ".pytest_cache", ".coverage",
    ".git", "evidencias", "relatorio",
)


def rodar(mutante=None):
    """Roda a suíte numa cópia do projeto; devolve o código de saída do pytest."""
    with tempfile.TemporaryDirectory() as tmp:
        copia = pathlib.Path(tmp) / "proj"
        shutil.copytree(RAIZ, copia, ignore=IGNORAR)
        if mutante is not None:
            _, arquivo, original, mutado = mutante
            alvo = copia / arquivo
            texto = alvo.read_text(encoding="utf-8")
            if original not in texto:
                raise SystemExit(
                    f"padrao nao encontrado em {arquivo}:\n  {original!r}\n"
                    "O codigo mudou; atualize a lista de mutantes."
                )
            alvo.write_text(texto.replace(original, mutado, 1), encoding="utf-8")
        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", SUITE, "-q", "-x", "-p", "no:cacheprovider"],
            cwd=copia, capture_output=True, text=True,
        )
        return resultado.returncode


def main():
    analisador = argparse.ArgumentParser(description=__doc__)
    analisador.add_argument("--relatorio", help="arquivo onde gravar o resultado")
    argumentos = analisador.parse_args()

    if rodar() != 0:
        raise SystemExit("A suite de unidade precisa passar no codigo original.")

    linhas = [
        "MUTATION TESTING — modulos de suporte",
        "",
        f"Suite avaliada: {SUITE}",
        "MORTO = a suite detectou a alteracao | VIVO = lacuna na suite",
        "",
    ]
    mortos = 0
    for mutante in MUTANTES:
        morto = rodar(mutante) != 0
        mortos += morto
        marca = "MORTO" if morto else "VIVO "
        linha = f"{marca}  {mutante[0]}"
        print(linha)
        linhas.append(linha)

    total = len(MUTANTES)
    resumo = f"\nScore de mutantes mortos: {mortos}/{total} = {100 * mortos // total}%"
    print(resumo)
    linhas.append(resumo)

    if argumentos.relatorio:
        destino = pathlib.Path(argumentos.relatorio)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text("\n".join(linhas) + "\n", encoding="utf-8")
        print(f"relatorio gravado em {destino}")


if __name__ == "__main__":
    main()
