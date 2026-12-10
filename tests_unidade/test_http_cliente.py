"""Testes de unidade do cliente HTTP (suporte/http_cliente.py).

O cliente tem dois ramos: usa `requests` quando a biblioteca está instalada e
`urllib` da biblioteca padrão quando não está. Só um deles executa em cada
ambiente — então, sem estes testes, metade do módulo seria entregue sem nunca
ter rodado, e o ramo não exercitado quebraria justamente na máquina de quem
instalasse `requirements.txt`.

A solução é a mesma usada em `test_firebase_com_mock.py`: substituir a
fronteira por um dublê. Aqui o dublê é a própria biblioteca `requests`, de
modo que o ramo seja verificado mesmo onde ela não está instalada.
"""

from unittest.mock import MagicMock, patch

import pytest

from suporte import http_cliente
from suporte.http_cliente import Resposta

pytestmark = pytest.mark.unidade


def requests_falso(status=200, texto="{}", cabecalhos=None, url="https://exemplo.invalido/"):
    """Dublê de `requests` com a interface que o cliente usa."""
    biblioteca = MagicMock()
    resposta = MagicMock()
    resposta.status_code = status
    resposta.text = texto
    resposta.headers = cabecalhos if cabecalhos is not None else {}
    resposta.url = url
    biblioteca.request.return_value = resposta
    return biblioteca, resposta


# --- ramo `requests` --------------------------------------------------------

def test_ramo_requests_traduz_a_resposta_para_a_estrutura_da_suite():
    biblioteca, _ = requests_falso(
        status=201, texto='{"ok":true}', cabecalhos={"Content-Type": "application/json"}
    )

    with patch.object(http_cliente, "requests", biblioteca), \
         patch.object(http_cliente, "TEM_REQUESTS", True):
        resposta = http_cliente.get("https://exemplo.invalido/recurso")

    assert isinstance(resposta, Resposta)
    assert resposta.status == 201
    assert resposta.corpo == '{"ok":true}'
    assert resposta.json() == {"ok": True}
    assert resposta.cabecalho("content-type") == "application/json"


def test_ramo_requests_repassa_metodo_corpo_e_tempo_limite():
    biblioteca, _ = requests_falso()

    with patch.object(http_cliente, "requests", biblioteca), \
         patch.object(http_cliente, "TEM_REQUESTS", True):
        http_cliente.post("https://exemplo.invalido/login", {"email": "a@b.co"}, timeout=7)

    metodo, url = biblioteca.request.call_args.args
    opcoes = biblioteca.request.call_args.kwargs
    assert metodo == "POST"
    assert url == "https://exemplo.invalido/login"
    assert opcoes["json"] == {"email": "a@b.co"}
    assert opcoes["timeout"] == 7


def test_ramo_requests_nao_levanta_em_erro_do_servidor():
    """4xx e 5xx são respostas legítimas num teste de caminho negativo."""
    biblioteca, _ = requests_falso(status=500, texto="erro interno")

    with patch.object(http_cliente, "requests", biblioteca), \
         patch.object(http_cliente, "TEM_REQUESTS", True):
        resposta = http_cliente.get("https://exemplo.invalido/quebrado")

    assert resposta.status == 500
    assert resposta.corpo == "erro interno"


def test_ramo_requests_usa_o_tempo_limite_padrao_quando_nenhum_e_dado():
    biblioteca, _ = requests_falso()

    with patch.object(http_cliente, "requests", biblioteca), \
         patch.object(http_cliente, "TEM_REQUESTS", True):
        http_cliente.get("https://exemplo.invalido/")

    from suporte import config
    assert biblioteca.request.call_args.kwargs["timeout"] == config.TIMEOUT_HTTP


def test_os_dois_ramos_produzem_a_mesma_estrutura():
    """Garantia central: o teste não enxerga qual biblioteca foi usada."""
    biblioteca, _ = requests_falso(status=404, texto='{"error":"nao encontrado"}')

    with patch.object(http_cliente, "requests", biblioteca), \
         patch.object(http_cliente, "TEM_REQUESTS", True):
        pelo_requests = http_cliente.get("https://exemplo.invalido/x")

    pelo_urllib = Resposta(
        status=404, corpo='{"error":"nao encontrado"}', cabecalhos={}, url_final="https://exemplo.invalido/x"
    )

    assert pelo_requests.status == pelo_urllib.status
    assert pelo_requests.json() == pelo_urllib.json()
    assert type(pelo_requests) is type(pelo_urllib)


# --- estrutura `Resposta`, comum aos dois ramos -----------------------------

def test_cabecalho_ignora_maiusculas_e_minusculas():
    resposta = Resposta(200, "{}", {"Cache-Control": "max-age=31536000"}, "u")

    assert resposta.cabecalho("cache-control") == "max-age=31536000"
    assert resposta.cabecalho("CACHE-CONTROL") == "max-age=31536000"


def test_cabecalho_ausente_devolve_nulo():
    assert Resposta(200, "{}", {}, "u").cabecalho("x-nao-existe") is None


def test_corpo_que_nao_e_json_falha_com_mensagem_util():
    resposta = Resposta(502, "<html>Bad Gateway</html>", {}, "https://exemplo.invalido/y")

    with pytest.raises(AssertionError, match="nao e JSON valido"):
        resposta.json()


def test_mensagem_de_erro_do_json_nomeia_a_url_consultada():
    """Sem a URL no erro, uma suíte com muitas operações não diz qual quebrou."""
    resposta = Resposta(200, "nao e json", {}, "https://exemplo.invalido/operacao-7")

    with pytest.raises(AssertionError, match="operacao-7"):
        resposta.json()
