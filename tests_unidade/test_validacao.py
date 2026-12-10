"""Testes de unidade das regras de validação do formulário de contato.

O módulo sob teste (suporte/validacao.py) codifica o comportamento que o
requisito RF-07 da Entrega 1 espera do formulário de contato — que é
*diferente* do que o sistema faz hoje. Os defeitos DEF-004 (aceita e-mail sem
domínio de topo) e DEF-005 (aceita campo só com espaços) foram reportados
exatamente por essa divergência.

Este módulo é, portanto, o oráculo executável do RF-07: a suíte de UI compara
o que o sistema faz com o que estas funções dizem que deveria acontecer.
"""

import pytest

from suporte import validacao

pytestmark = pytest.mark.unidade


# --- e-mail: classes de equivalência da Tabela 7 da Entrega 1 ---------------

@pytest.mark.parametrize(
    "valor",
    [
        "membro@bajauea.com",
        "contato@empresa.com.br",
        "a.b+tag@sub.dominio.org",
    ],
)
def test_aceita_email_com_parte_local_dominio_e_dominio_de_topo(valor):
    """CE1 — classe válida."""
    assert validacao.email_aceitavel(valor) is True


@pytest.mark.parametrize(
    "valor, classe",
    [
        ("", "CE2 — campo vazio"),
        ("teste", "CE3 — sem @"),
        ("teste@", "CE4 — sem domínio após o @"),
        ("teste@@teste.com", "CE5 — mais de um @"),
        ("teste@teste", "CE6 — domínio sem domínio de topo (DEF-004)"),
        ("a@b.c", "CE6 — domínio de topo de uma letra só; o menor real tem duas"),
        ("teste@teste.", "CE6 — ponto final sem domínio de topo"),
        ("   ", "CE7 — somente espaços"),
        ("@teste.com", "sem parte local"),
    ],
)
def test_rejeita_email_das_classes_invalidas(valor, classe):
    assert validacao.email_aceitavel(valor) is False, classe


def test_rejeita_email_que_nao_e_texto():
    assert validacao.email_aceitavel(None) is False


@pytest.mark.parametrize(
    "valor",
    ["  membro@bajauea.com", "membro@bajauea.com  ", "\tmembro@bajauea.com\n"],
)
def test_aceita_email_valido_com_espaco_nas_bordas(valor):
    """Espaço colado por copiar e colar não deve invalidar o endereço.

    Lacuna encontrada por mutation testing: o mutante que removia o
    `.strip()` antes de validar sobrevivia a' suite.
    """
    assert validacao.email_aceitavel(valor) is True


# --- campos de texto: limite inferior efetivo (DEF-005) ---------------------

@pytest.mark.parametrize("valor", ["A", "Orçamento de patrocínio", "  texto com borda  "])
def test_campo_com_conteudo_util_esta_preenchido(valor):
    assert validacao.campo_preenchido(valor) is True


@pytest.mark.parametrize(
    "valor, caso",
    [
        ("", "zero caractere"),
        ("   ", "três espaços — DEF-005"),
        ("\t\n ", "espaços em branco de outros tipos"),
        (None, "ausente"),
    ],
)
def test_campo_sem_conteudo_util_nao_esta_preenchido(valor, caso):
    assert validacao.campo_preenchido(valor) is False, caso


# --- veredito do formulário inteiro (RF-07) ---------------------------------

def test_formulario_completo_e_valido():
    assert validacao.formulario_contato_valido(
        nome="Thiago", email="contato@empresa.com.br",
        assunto="Patrocínio", mensagem="Gostaria de conversar."
    ) is True


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("nome", "   "),
        ("email", "teste@teste"),
        ("assunto", ""),
        ("mensagem", "   "),
    ],
)
def test_formulario_invalido_quando_um_campo_falha(campo, valor):
    dados = {
        "nome": "Thiago", "email": "contato@empresa.com.br",
        "assunto": "Patrocínio", "mensagem": "Gostaria de conversar.",
    }
    dados[campo] = valor
    assert validacao.formulario_contato_valido(**dados) is False


def test_formulario_invalido_aponta_quais_campos_falharam():
    problemas = validacao.problemas_do_formulario(
        nome="   ", email="teste@teste", assunto="Patrocínio", mensagem="Olá."
    )
    assert set(problemas) == {"nome", "email"}


def test_formulario_valido_nao_aponta_problema():
    assert validacao.problemas_do_formulario(
        nome="Thiago", email="contato@empresa.com.br",
        assunto="Patrocínio", mensagem="Olá."
    ) == []
