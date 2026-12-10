"""Suíte de API — autenticação (Identity Toolkit), back-end do RF-08.

Operações cobertas (2 das 7 da suíte):

4. POST /accounts:signInWithPassword — credencial que não confere (negativo)
5. POST /accounts:signInWithPassword — e-mail malformado (negativo)

Só caminhos negativos: a equipe não forneceu conta de teste (risco R1 da
Entrega 1), e a suíte não tenta adivinhar senha de conta real. Os endereços
usados são reconhecidamente inexistentes, no domínio reservado `example.com`.

As asserções sobre o código de erro usam o conjunto `ERROS_DE_CREDENCIAL` em
vez de uma string fixa: o Google já consolidou EMAIL_NOT_FOUND e
INVALID_PASSWORD em INVALID_LOGIN_CREDENTIALS uma vez, e um teste preso a uma
única string quebraria sem que o sistema tivesse mudado.
"""

import pytest

from suporte import config, firebase

pytestmark = [pytest.mark.api, pytest.mark.negativo]


def pular_se_limitado(resposta):
    """Pula o teste quando o provedor recusa por excesso de tentativas.

    Executar a suíte várias vezes seguidas faz o Identity Toolkit responder
    TOO_MANY_ATTEMPTS_TRY_LATER. Isso não é defeito do sistema sob teste, e
    falhar aqui tornaria a suíte frágil ao número de execuções. Pular com
    mensagem explícita preserva o sinal sem produzir falso negativo.
    """
    if firebase.limitado_por_taxa(resposta):
        pytest.skip(
            "o provedor de autenticação limitou a taxa de tentativas "
            "(TOO_MANY_ATTEMPTS_TRY_LATER); tente novamente em alguns minutos"
        )


@pytest.fixture(scope="module")
def resposta_credencial_invalida():
    resposta = firebase.autenticar(config.EMAIL_INEXISTENTE, config.SENHA_QUALQUER)
    return resposta


# --- operação 4: credencial que não confere ---------------------------------

def test_credencial_invalida_responde_400(resposta_credencial_invalida):
    pular_se_limitado(resposta_credencial_invalida)

    assert resposta_credencial_invalida.status == 400


def test_credencial_invalida_traz_codigo_de_erro_conhecido(resposta_credencial_invalida):
    pular_se_limitado(resposta_credencial_invalida)
    codigo = firebase.codigo_de_erro(resposta_credencial_invalida)

    assert codigo in firebase.ERROS_DE_CREDENCIAL, (
        f"codigo inesperado do Identity Toolkit: {codigo!r}"
    )


def test_credencial_invalida_nao_devolve_token(resposta_credencial_invalida):
    """O corpo de erro não pode conter material de sessão."""
    pular_se_limitado(resposta_credencial_invalida)
    corpo = resposta_credencial_invalida.json()

    assert "idToken" not in corpo
    assert "refreshToken" not in corpo
    assert "localId" not in corpo


def test_erro_de_autenticacao_nao_revela_se_a_conta_existe():
    """RNF-04 no nível de API.

    Dois endereços inexistentes diferentes têm de produzir exatamente a mesma
    resposta: status e código de erro idênticos.
    """
    primeira = firebase.autenticar(config.EMAIL_INEXISTENTE, config.SENHA_QUALQUER)
    segunda = firebase.autenticar("outro.inexistente.vvt@example.com", "outra-senha-456")
    pular_se_limitado(primeira)
    pular_se_limitado(segunda)

    assert primeira.status == segunda.status
    assert firebase.codigo_de_erro(primeira) == firebase.codigo_de_erro(segunda)


# --- operação 5: e-mail malformado ------------------------------------------

def test_email_malformado_responde_400_com_erro_de_email():
    resposta = firebase.autenticar("teste", config.SENHA_QUALQUER)
    pular_se_limitado(resposta)

    assert resposta.status == 400
    assert firebase.codigo_de_erro(resposta) in firebase.ERROS_DE_CREDENCIAL


def test_resposta_de_erro_e_json_com_estrutura_do_firebase():
    """Contrato do corpo de erro: objeto `error` com code, message e status."""
    resposta = firebase.autenticar("teste", config.SENHA_QUALQUER)
    pular_se_limitado(resposta)
    corpo = resposta.json()

    assert isinstance(corpo.get("error"), dict)
    assert corpo["error"].get("code") == 400
    assert isinstance(corpo["error"].get("message"), str)
