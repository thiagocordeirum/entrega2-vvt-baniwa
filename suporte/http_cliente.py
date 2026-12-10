"""Cliente HTTP mínimo usado pela suíte de API.

Usa `requests` quando está instalado (é a biblioteca indicada no enunciado e
está declarada em requirements.txt). Quando não está, cai para `urllib` da
biblioteca padrão, de modo que a suíte de API execute mesmo num ambiente onde
só o Python esteja disponível — o critério "Funcionamento" do enunciado pune
suíte que não roda.

A escolha fica isolada aqui: os testes só enxergam `Resposta`, com a mesma
forma nos dois casos.
"""

import json as _json
import urllib.error
import urllib.request
from dataclasses import dataclass, field

from suporte import config

try:  # pragma: no cover - depende do ambiente
    import requests

    TEM_REQUESTS = True
except ImportError:  # pragma: no cover - depende do ambiente
    requests = None
    TEM_REQUESTS = False


@dataclass
class Resposta:
    """Resposta HTTP, independente da biblioteca que a produziu."""

    status: int
    corpo: str
    cabecalhos: dict = field(default_factory=dict)
    url_final: str = ""

    def json(self):
        """Corpo desserializado; AssertionError se não for JSON válido."""
        try:
            return _json.loads(self.corpo)
        except ValueError as erro:
            raise AssertionError(
                f"resposta de {self.url_final} nao e JSON valido: {erro}"
            ) from erro

    def cabecalho(self, nome):
        """Busca cabeçalho sem diferenciar maiúsculas de minúsculas."""
        alvo = nome.lower()
        for chave, valor in self.cabecalhos.items():
            if chave.lower() == alvo:
                return valor
        return None


def _com_requests(metodo, url, corpo_json, timeout):
    resposta = requests.request(
        metodo, url, json=corpo_json, timeout=timeout,
        headers={"Accept": "application/json, text/html"},
    )
    return Resposta(
        status=resposta.status_code,
        corpo=resposta.text,
        cabecalhos=dict(resposta.headers),
        url_final=resposta.url,
    )


def _com_urllib(metodo, url, corpo_json, timeout):
    dados = _json.dumps(corpo_json).encode() if corpo_json is not None else None
    cabecalhos = {"Accept": "application/json, text/html"}
    if dados is not None:
        cabecalhos["Content-Type"] = "application/json"
    requisicao = urllib.request.Request(url, data=dados, headers=cabecalhos, method=metodo)
    try:
        with urllib.request.urlopen(requisicao, timeout=timeout) as resposta:
            return Resposta(
                status=resposta.status,
                corpo=resposta.read().decode("utf-8", "replace"),
                cabecalhos=dict(resposta.headers),
                url_final=resposta.url,
            )
    except urllib.error.HTTPError as erro:
        # 4xx e 5xx são respostas legítimas num teste de caminho negativo.
        return Resposta(
            status=erro.code,
            corpo=erro.read().decode("utf-8", "replace"),
            cabecalhos=dict(erro.headers),
            url_final=url,
        )


def requisitar(metodo, url, corpo_json=None, timeout=None):
    """Executa a requisição e devolve `Resposta`, sem levantar em 4xx/5xx."""
    timeout = timeout or config.TIMEOUT_HTTP
    executor = _com_requests if TEM_REQUESTS else _com_urllib
    return executor(metodo.upper(), url, corpo_json, timeout)


def get(url, **kwargs):
    return requisitar("GET", url, **kwargs)


def post(url, corpo_json=None, **kwargs):
    return requisitar("POST", url, corpo_json=corpo_json, **kwargs)
