"""Fluxo crítico 3 — Contato e captação de patrocínio (RF-07, RNF-02).

É o fluxo de conversão do sistema: o canal por onde patrocinador e candidato
chegam à equipe. Automatiza os casos CT-012 a CT-015 e CT-017 da Entrega 1.

A suíte para na fronteira da validação e **nunca conclui um envio**: o
formulário dispara e-mail real para a caixa da equipe por uma API externa.
É o risco R2 registrado na Entrega 1, e por isso o CT-016 (envio válido)
segue sem automação.

O oráculo não é o comportamento do sistema: é `suporte/validacao.py`, que
codifica o que o RF-07 exige. Onde os dois discordam, está um defeito.
"""

import pytest

from suporte import validacao
from tests_ui.paginas.contato import PaginaContato

pytestmark = pytest.mark.ui

VALIDOS = {
    "nome": "Thiago Cordeiro de Melo",
    "email": "contato@empresa.com.br",
    "assunto": "Proposta de patrocinio",
    "mensagem": "Gostaria de conhecer os planos de patrocinio da equipe.",
}


def test_formulario_de_contato_apresenta_os_quatro_campos(navegador):
    """CT-012 (pré-condição) — RF-07."""
    pagina = PaginaContato(navegador).abrir()

    for campo in ("nome", "email", "assunto", "mensagem"):
        assert pagina.elemento_visivel(PaginaContato.CAMPOS[campo]).is_displayed()
    assert pagina.botao_de_envio().is_displayed()


@pytest.mark.negativo
def test_envio_com_todos_os_campos_vazios_e_bloqueado(navegador):
    """CT-012 — RF-07, limite inferior de zero caractere."""
    pagina = PaginaContato(navegador).abrir()

    assert pagina.formulario_valido() is False
    for campo in ("nome", "email", "assunto", "mensagem"):
        assert pagina.mensagem_de_validacao(campo) != "", campo


@pytest.mark.negativo
@pytest.mark.parametrize(
    "email, classe",
    [
        ("teste", "CE3 — sem @"),
        ("teste@", "CE4 — sem domínio após o @"),
        ("teste@@teste.com", "CE5 — mais de um @"),
    ],
)
def test_email_em_formato_invalido_e_recusado(navegador, email, classe):
    """CT-013 — RF-07 e RNF-02: o sistema acerta nestas três classes."""
    pagina = PaginaContato(navegador).abrir()

    pagina.preencher(**{**VALIDOS, "email": email})

    assert pagina.campo_valido("email") is False, classe
    assert pagina.mensagem_de_validacao("email") != ""
    assert pagina.formulario_valido() is False


@pytest.mark.defeito
@pytest.mark.negativo
@pytest.mark.xfail(
    strict=True,
    reason="DEF-004 (em aberto): o sistema aceita e-mail sem domínio de topo, "
           "porque só usa a validação nativa de type='email'",
)
def test_email_sem_dominio_de_topo_deveria_ser_recusado(navegador):
    """CT-014 — RF-07, classe CE6.

    `teste@teste` não permite resposta à mensagem. O oráculo do RF-07
    (suporte/validacao.py) o rejeita; o sistema o aceita.
    """
    assert validacao.email_aceitavel("teste@teste") is False  # o que o RF-07 exige

    pagina = PaginaContato(navegador).abrir()
    pagina.preencher(**{**VALIDOS, "email": "teste@teste"})

    assert pagina.formulario_valido() is False


@pytest.mark.defeito
@pytest.mark.negativo
@pytest.mark.xfail(
    strict=True,
    reason="DEF-005 (em aberto): o atributo required considera preenchido "
           "qualquer texto não vazio, inclusive espaços",
)
def test_campos_so_com_espacos_deveriam_ser_recusados(navegador):
    """CT-015 — RF-07, limite inferior efetivo de conteúdo útil."""
    brancos = {"nome": "   ", "assunto": "   ", "mensagem": "   "}
    assert validacao.formulario_contato_valido(
        email=VALIDOS["email"], **brancos
    ) is False  # o que o RF-07 exige

    pagina = PaginaContato(navegador).abrir()
    pagina.preencher(email=VALIDOS["email"], **brancos)

    assert pagina.formulario_valido() is False


@pytest.mark.defeito
def test_evidencia_dos_def_004_e_def_005_o_sistema_aceita_entrada_invalida(navegador):
    """Evidência observada de CT-014 e CT-015, sem concluir o envio."""
    pagina = PaginaContato(navegador).abrir()

    pagina.preencher(nome="   ", email="teste@teste", assunto="   ", mensagem="   ")

    assert pagina.formulario_valido() is True, "o sistema liberaria este envio"
    assert validacao.problemas_do_formulario(
        nome="   ", email="teste@teste", assunto="   ", mensagem="   "
    ) == ["nome", "email", "assunto", "mensagem"]


def test_formulario_com_dados_validos_fica_pronto_para_envio(navegador):
    """CT-016 (parte automatizável) — RF-07.

    Verifica que a entrada válida é aceita pela validação, sem clicar em
    enviar: o clique dispararia e-mail real para a equipe (risco R2).
    """
    pagina = PaginaContato(navegador).abrir()

    pagina.preencher(**VALIDOS)

    assert validacao.formulario_contato_valido(**VALIDOS) is True
    assert pagina.formulario_valido() is True
    for campo in ("nome", "email", "assunto", "mensagem"):
        assert pagina.campo_valido(campo) is True, campo


@pytest.mark.defeito
def test_evidencia_do_def_007_botao_de_envio_sem_estado_de_processamento(navegador):
    """CT-017 — RNF-02.

    O botão não declara estado desabilitado nem rótulo de envio, ao contrário
    do botão de login do mesmo sistema. Verificado sem submeter o formulário.
    """
    pagina = PaginaContato(navegador).abrir()
    pagina.preencher(**VALIDOS)

    botao = pagina.botao_de_envio()

    assert botao.get_attribute("disabled") is None
    assert "ENVIANDO" not in botao.text.upper()
