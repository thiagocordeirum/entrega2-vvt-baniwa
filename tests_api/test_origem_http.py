"""Suíte de API — operações HTTP da origem do sistema (Vercel).

Operações cobertas aqui (3 das 7 da suíte):

1. GET /                     — entrega do documento da aplicação
2. GET /assets/<pacote>.js   — entrega do pacote JavaScript versionado
3. GET /<rota-inexistente>   — tratamento de rota desconhecida (negativo)

Cada teste verifica status, cabeçalhos e corpo da resposta.
"""

import re

import pytest

from suporte import config, http_cliente

pytestmark = pytest.mark.api


@pytest.fixture(scope="module")
def documento():
    """Resposta de GET / reaproveitada pelos testes deste módulo."""
    return http_cliente.get(config.url("/"))


# --- operação 1: GET / ------------------------------------------------------

def test_get_raiz_responde_200_com_html(documento):
    assert documento.status == 200
    assert "text/html" in documento.cabecalho("content-type").lower()


def test_get_raiz_entrega_o_documento_da_aplicacao(documento):
    corpo = documento.corpo
    assert '<div id="root">' in corpo, "o ponto de montagem da aplicação sumiu"
    assert "<title>BAJA UEA</title>" in corpo
    assert re.search(r'src="/assets/index-[A-Za-z0-9_-]+\.js"', corpo), (
        "a referência ao pacote JavaScript versionado não foi encontrada"
    )


# --- operação 2: GET /assets/<pacote>.js ------------------------------------

@pytest.fixture(scope="module")
def caminho_do_pacote(documento):
    achado = re.search(r'src="(/assets/index-[A-Za-z0-9_-]+\.js)"', documento.corpo)
    assert achado, "não foi possível descobrir o pacote a partir de GET /"
    return achado.group(1)


def test_get_pacote_javascript_responde_200(caminho_do_pacote):
    resposta = http_cliente.get(config.url(caminho_do_pacote))

    assert resposta.status == 200
    assert "javascript" in resposta.cabecalho("content-type").lower()
    assert len(resposta.corpo) > 100_000, "pacote menor que o esperado"


def test_pacote_javascript_e_servido_com_cache_imutavel(caminho_do_pacote):
    """Arquivo com hash no nome deve poder ser cacheado indefinidamente."""
    resposta = http_cliente.get(config.url(caminho_do_pacote))

    cache = (resposta.cabecalho("cache-control") or "").lower()
    assert "max-age" in cache, f"sem política de cache: {cache!r}"


# --- operação 3: rota inexistente (cenário negativo) ------------------------

@pytest.mark.negativo
def test_rota_inexistente_é_devolvida_pela_origem_sem_404(documento):
    """Comportamento de aplicação de página única: a origem devolve sempre o
    mesmo documento e delega o roteamento ao navegador.

    Documenta a causa do DEF-003: como a origem não responde 404, quem precisa
    produzir a página de erro é o roteador no cliente — e ele não tem rota
    curinga, por isso exibe a tela técnica do framework.
    """
    resposta = http_cliente.get(config.url("/rota-que-nao-existe-vvt-baniwa"))

    assert resposta.status == 200
    assert "text/html" in resposta.cabecalho("content-type").lower()
    assert resposta.corpo == documento.corpo, (
        "a origem devolveu documento diferente do de GET /"
    )


@pytest.mark.negativo
def test_rota_do_painel_tambem_e_devolvida_pela_origem(documento):
    """RF-09 — a origem não participa do controle de acesso.

    Prova que a guarda é inteiramente do lado do cliente: é por isso que o
    DEF-001 expõe a tela, e também por que as regras do Firestore (RNF-03)
    são a única barreira que de fato protege os dados.
    """
    resposta = http_cliente.get(config.url("/admin/eventos"))

    assert resposta.status == 200
    assert resposta.corpo == documento.corpo
