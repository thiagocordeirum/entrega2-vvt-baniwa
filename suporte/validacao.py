"""Regras de validação do formulário de contato (RF-07).

Oráculo executável: estas funções dizem o que o formulário de contato
*deveria* aceitar, segundo o requisito RF-07 da Entrega 1. O sistema sob teste
diverge delas em dois pontos já reportados:

* DEF-004 — o sistema aceita ``teste@teste`` (domínio sem domínio de topo),
  porque se apoia apenas na validação nativa de ``type="email"``, que por
  especificação do HTML não exige ponto no domínio;
* DEF-005 — o sistema aceita campos preenchidos só com espaços, porque o
  atributo ``required`` considera preenchido qualquer texto não vazio.

A suíte de UI compara o comportamento observado com o veredito destas funções.
"""

import re

#: Exige parte local, um único @, domínio e domínio de topo com 2+ letras.
#: Deliberadamente mais restrito que a validação nativa do navegador — é essa
#: diferença que o DEF-004 descreve.
_EMAIL = re.compile(
    r"^[A-Za-z0-9!#$%&'*+/=?^_`{|}~.-]+"
    r"@"
    r"[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?"
    r"(\.[A-Za-z0-9]([A-Za-z0-9-]*[A-Za-z0-9])?)*"
    r"\.[A-Za-z]{2,}$"
)

CAMPOS_OBRIGATORIOS = ("nome", "email", "assunto", "mensagem")


def email_aceitavel(valor):
    """True se `valor` é um e-mail para o qual a equipe consegue responder."""
    if not isinstance(valor, str):
        return False
    return _EMAIL.match(valor.strip()) is not None


def campo_preenchido(valor):
    """True se `valor` tem conteúdo útil — espaços em branco não contam."""
    if not isinstance(valor, str):
        return False
    return valor.strip() != ""


def problemas_do_formulario(nome, email, assunto, mensagem):
    """Lista os campos que reprovam, na ordem de CAMPOS_OBRIGATORIOS."""
    valores = {"nome": nome, "email": email, "assunto": assunto, "mensagem": mensagem}
    problemas = []
    for campo in CAMPOS_OBRIGATORIOS:
        valor = valores[campo]
        valido = email_aceitavel(valor) if campo == "email" else campo_preenchido(valor)
        if not valido:
            problemas.append(campo)
    return problemas


def formulario_contato_valido(nome, email, assunto, mensagem):
    """True se o formulário inteiro pode ser enviado, segundo o RF-07."""
    return problemas_do_formulario(nome, email, assunto, mensagem) == []
