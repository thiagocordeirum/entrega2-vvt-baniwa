"""Fluxo crítico 1 — Autenticação de membro (RF-08).

É o fluxo de login exigido pelo enunciado. Automatiza os casos CT-018 a
CT-021 da Entrega 1. O CT-022 (login bem-sucedido) continua sem automação
pelo mesmo motivo registrado lá: a equipe não forneceu credencial de teste
(risco R1). A suíte nunca tenta adivinhar senha de conta real — os caminhos
negativos usam um endereço reconhecidamente inexistente.
"""

import pytest

from suporte import config
from tests_ui.paginas.login import PaginaLogin

pytestmark = pytest.mark.ui


def test_pagina_de_login_apresenta_o_formulario(navegador):
    """CT-018 (pré-condição) — RF-08."""
    pagina = PaginaLogin(navegador).abrir()

    assert pagina.caminho_atual == "/login"
    assert pagina.elemento_visivel(PaginaLogin.CAMPO_EMAIL).is_displayed()
    assert pagina.elemento_visivel(PaginaLogin.CAMPO_SENHA).is_displayed()
    assert pagina.elemento_visivel(PaginaLogin.BOTAO_ACESSAR).is_displayed()


@pytest.mark.negativo
def test_login_com_campos_vazios_e_bloqueado_no_cliente(navegador):
    """CT-018 — RF-08, regra R1/R2 da tabela de decisão da Entrega 1.

    Nenhuma requisição de autenticação deve partir: a validação nativa barra
    o envio e aponta os dois campos obrigatórios.
    """
    pagina = PaginaLogin(navegador).abrir()

    assert pagina.formulario_valido() is False
    assert pagina.mensagem_de_validacao(PaginaLogin.CAMPO_EMAIL) != ""
    assert pagina.mensagem_de_validacao(PaginaLogin.CAMPO_SENHA) != ""

    pagina.enviar()
    assert pagina.caminho_atual == "/login"
    assert pagina.houve_sucesso() is False


@pytest.mark.negativo
def test_login_com_senha_incorreta_mostra_falha_e_nao_concede_acesso(navegador):
    """CT-019 — RF-08 e RNF-02, regra R3 da tabela de decisão."""
    pagina = PaginaLogin(navegador).abrir()

    pagina.entrar(config.EMAIL_INEXISTENTE, config.SENHA_QUALQUER)

    assert pagina.esperar_falha_de_autenticacao() is True
    assert pagina.caminho_atual == "/login"
    assert pagina.houve_sucesso() is False


@pytest.mark.negativo
def test_mensagem_de_erro_nao_revela_se_a_conta_existe(navegador):
    """CT-020 — RNF-04.

    Boa prática de segurança: a resposta para conta inexistente deve ser
    indistinguível da resposta para senha errada. Como não há conta de teste,
    comparam-se dois endereços inexistentes diferentes — a mensagem tem de ser
    a mesma, e nunca pode nomear o motivo real.
    """
    pagina = PaginaLogin(navegador).abrir()
    pagina.entrar("outro.inexistente.vvt@example.com", config.SENHA_QUALQUER)
    assert pagina.esperar_falha_de_autenticacao() is True

    texto = pagina.texto_da_pagina.lower()
    for vazamento in ("não cadastrado", "nao cadastrado", "usuário não encontrado",
                      "user not found", "senha incorreta para"):
        assert vazamento not in texto, f"mensagem revela o motivo: {vazamento!r}"


@pytest.mark.negativo
def test_email_em_formato_invalido_e_barrado_antes_do_envio(navegador):
    """CT-019 (partição CE3) — RF-08."""
    pagina = PaginaLogin(navegador).abrir()

    pagina.preencher("teste", config.SENHA_QUALQUER)

    assert pagina.formulario_valido() is False
    assert pagina.mensagem_de_validacao(PaginaLogin.CAMPO_EMAIL) != ""


@pytest.mark.negativo
def test_senha_abaixo_do_minimo_nao_concede_acesso(navegador):
    """CT-021 — RF-08, valor-limite do mínimo de 6 caracteres do Firebase."""
    pagina = PaginaLogin(navegador).abrir()

    pagina.entrar(config.EMAIL_INEXISTENTE, "12345")

    assert pagina.esperar_falha_de_autenticacao() is True
    assert pagina.houve_sucesso() is False


def test_login_nao_deixa_sessao_aberta_apos_tentativa_falha(navegador):
    """CT-019 + CT-023 — RF-08 e RF-09: tentativa falha não abre o painel."""
    pagina = PaginaLogin(navegador).abrir()
    pagina.entrar(config.EMAIL_INEXISTENTE, config.SENHA_QUALQUER)
    assert pagina.esperar_falha_de_autenticacao() is True

    pagina.abrir("/admin")

    assert pagina.esperar_caminho("/login").caminho_atual == "/login"
