"""Testes de unidade do cliente Firebase, com a dependência externa isolada.

Item extra "Mocks ou stubs" do enunciado. A dependência externa isolada é a
**rede** — Identity Toolkit e Cloud Firestore. Aqui ela é substituída por um
dublê, de modo que estes testes:

* rodam sem rede e em milissegundos, enquanto os de `tests_api/` levam segundos;
* exercitam caminhos que seria caro ou impossível provocar de verdade, como
  uma resposta 500 do provedor ou um corpo de erro fora do formato esperado;
* verificam o que `suporte/firebase.py` faz com a resposta — montagem da URL,
  do corpo e extração do código de erro — sem depender do que o Google
  responde hoje.

A técnica usada é `unittest.mock.patch` da biblioteca padrão, substituindo
`suporte.firebase.http_cliente`. Não se faz mock do módulo sob teste, só da
fronteira que ele atravessa.
"""

from unittest.mock import patch

import pytest

from suporte import config, firebase
from suporte.http_cliente import Resposta

pytestmark = pytest.mark.unidade


def resposta_falsa(status, corpo, url="https://exemplo.invalido"):
    """Dublê de resposta HTTP, na mesma forma que o cliente real devolve."""
    return Resposta(status=status, corpo=corpo, cabecalhos={}, url_final=url)


ERRO_CREDENCIAL = (
    '{"error":{"code":400,"message":"INVALID_LOGIN_CREDENTIALS",'
    '"errors":[{"message":"INVALID_LOGIN_CREDENTIALS","domain":"global"}]}}'
)
ERRO_PERMISSAO = (
    '{"error":{"code":403,"message":"Missing or insufficient permissions.",'
    '"status":"PERMISSION_DENIED"}}'
)


# --- montagem da requisição -------------------------------------------------

def test_autenticar_chama_o_endpoint_de_login_com_a_chave_do_projeto():
    with patch.object(firebase, "http_cliente") as rede:
        rede.post.return_value = resposta_falsa(400, ERRO_CREDENCIAL)

        firebase.autenticar("alguem@example.com", "segredo")

    url, corpo = rede.post.call_args.args
    assert "accounts:signInWithPassword" in url
    assert f"key={config.FIREBASE_API_KEY}" in url
    assert corpo == {
        "email": "alguem@example.com",
        "password": "segredo",
        "returnSecureToken": True,
    }


def test_ler_colecao_monta_a_url_do_firestore_com_o_projeto_correto():
    with patch.object(firebase, "http_cliente") as rede:
        rede.get.return_value = resposta_falsa(403, ERRO_PERMISSAO)

        firebase.ler_colecao("users")

    (url,) = rede.get.call_args.args
    assert f"/projects/{config.FIREBASE_PROJECT_ID}/" in url
    assert url.endswith("/documents/users")


def test_autenticar_nao_toca_a_rede_mais_de_uma_vez():
    """Uma tentativa por chamada — relevante porque o provedor limita taxa."""
    with patch.object(firebase, "http_cliente") as rede:
        rede.post.return_value = resposta_falsa(400, ERRO_CREDENCIAL)

        firebase.autenticar("alguem@example.com", "segredo")

    assert rede.post.call_count == 1


# --- leitura da resposta ----------------------------------------------------

def test_extrai_o_codigo_de_erro_de_credencial():
    resposta = resposta_falsa(400, ERRO_CREDENCIAL)

    assert firebase.codigo_de_erro(resposta) == "INVALID_LOGIN_CREDENTIALS"
    assert firebase.codigo_de_erro(resposta) in firebase.ERROS_DE_CREDENCIAL


def test_extrai_o_status_de_permissao_negada():
    resposta = resposta_falsa(403, ERRO_PERMISSAO)

    assert firebase.status_do_erro(resposta) == "PERMISSION_DENIED"


def test_resposta_de_sucesso_nao_tem_codigo_de_erro():
    resposta = resposta_falsa(200, '{"idToken":"abc","localId":"u1"}')

    assert firebase.codigo_de_erro(resposta) is None
    assert firebase.status_do_erro(resposta) is None


@pytest.mark.parametrize(
    "corpo, caso",
    [
        ('{"error":"texto solto"}', "error não é objeto"),
        ('{"error":{}}', "error vazio"),
        ("{}", "sem a chave error"),
    ],
)
def test_corpo_de_erro_fora_do_formato_nao_quebra_a_extracao(corpo, caso):
    """Robustez: o provedor pode mudar o formato sem avisar."""
    resposta = resposta_falsa(400, corpo)

    assert firebase.codigo_de_erro(resposta) is None, caso


def test_corpo_que_nao_e_json_falha_com_mensagem_util():
    """Um 502 do provedor devolve HTML; o erro precisa dizer isso."""
    resposta = resposta_falsa(502, "<html><body>Bad Gateway</body></html>")

    with pytest.raises(AssertionError, match="nao e JSON valido"):
        firebase.codigo_de_erro(resposta)


# --- limitação de taxa do provedor ------------------------------------------

def test_reconhece_a_limitacao_de_taxa_do_provedor():
    """Excesso de tentativas é condição de ambiente, não defeito do sistema."""
    resposta = resposta_falsa(
        400, '{"error":{"code":400,"message":"TOO_MANY_ATTEMPTS_TRY_LATER"}}'
    )

    assert firebase.limitado_por_taxa(resposta) is True


def test_credencial_invalida_nao_e_confundida_com_limitacao_de_taxa():
    assert firebase.limitado_por_taxa(resposta_falsa(400, ERRO_CREDENCIAL)) is False


def test_resposta_de_sucesso_nao_e_limitacao_de_taxa():
    assert firebase.limitado_por_taxa(resposta_falsa(200, '{"idToken":"abc"}')) is False


# --- caminhos que seria caro provocar de verdade ----------------------------

def test_indisponibilidade_do_provedor_e_repassada_sem_mascarar():
    """Um 503 não pode ser confundido com credencial inválida."""
    with patch.object(firebase, "http_cliente") as rede:
        rede.post.return_value = resposta_falsa(
            503, '{"error":{"code":503,"message":"The service is unavailable."}}'
        )

        resposta = firebase.autenticar("alguem@example.com", "segredo")

    assert resposta.status == 503
    assert firebase.codigo_de_erro(resposta) not in firebase.ERROS_DE_CREDENCIAL
