"""Suíte de API — dados (Cloud Firestore), back-end do RF-10 e do RNF-03.

Operações cobertas (2 das 7 da suíte):

6. GET /documents/eventos — leitura sem token (negativo)
7. GET /documents/users   — leitura sem token (negativo)

Foi aqui que a automação encontrou o que a Entrega 1 não tinha visto. Lá, o
RNF-03 foi dado como atendido porque a tela `/admin/eventos` recebia
`permission-denied`: a camada de dados foi observada **através do navegador**,
e só pela coleção que a tela consultava. Consultando a API diretamente,
coleção por coleção, aparece a inconsistência — `eventos` nega, `users` não.

Daí o defeito DEF-009, novo e crítico. Nenhum teste deste módulo imprime
conteúdo de documento: as asserções usam contagem e nome de campo, para que o
relatório de execução sirva de evidência sem virar ele próprio um vazamento.
"""

import pytest

from suporte import firebase

pytestmark = [pytest.mark.api, pytest.mark.negativo]

COLECOES_RESTRITAS = ["eventos", "users"]

#: Campos pessoais que o documento de membro carrega. Usados só pelo nome.
CAMPOS_PESSOAIS = {"name", "email", "birthDate", "course", "bio", "nickname"}


def _documentos(resposta):
    """Lista de documentos da resposta; vazia quando o acesso foi negado."""
    corpo = resposta.json()
    return corpo.get("documents", []) if "error" not in corpo else []


def _campos(resposta):
    return {campo for doc in _documentos(resposta) for campo in doc.get("fields", {})}


# --- a regra: RNF-03 vale para toda coleção ---------------------------------

def test_colecao_eventos_nega_leitura_anonima():
    """RNF-03 — comportamento correto, que serve de referência."""
    resposta = firebase.ler_colecao("eventos")

    assert resposta.status in (401, 403)
    assert firebase.status_do_erro(resposta) in ("PERMISSION_DENIED", "UNAUTHENTICATED")


@pytest.mark.defeito
@pytest.mark.xfail(
    strict=True,
    reason="DEF-009 (crítico, em aberto): a coleção 'users' permite leitura "
           "anônima e expõe dados pessoais dos membros",
)
def test_colecao_users_deveria_negar_leitura_anonima():
    """RNF-03 — a mesma regra que `eventos` cumpre, `users` não cumpre."""
    resposta = firebase.ler_colecao("users")

    assert resposta.status in (401, 403)


# --- evidência objetiva do DEF-009, sem expor conteúdo ----------------------

@pytest.mark.defeito
def test_evidencia_do_def_009_users_responde_200_sem_token():
    resposta = firebase.ler_colecao("users")

    assert resposta.status == 200, "DEF-009 pode ter sido corrigido — reveja o marcador"
    assert len(_documentos(resposta)) > 0


@pytest.mark.defeito
def test_evidencia_do_def_009_documentos_carregam_campos_pessoais():
    """Registra *quais* campos vazam, nunca os valores."""
    resposta = firebase.ler_colecao("users")

    expostos = CAMPOS_PESSOAIS & _campos(resposta)
    assert expostos, "nenhum campo pessoal encontrado — DEF-009 pode ter sido corrigido"
    # O nome do campo entra no relatório; o valor, jamais.
    assert "email" in expostos
    assert "birthDate" in expostos


@pytest.mark.defeito
def test_evidencia_do_def_009_alcance_equivale_ao_quadro_de_membros():
    """O número de documentos expostos bate com os 36 membros ativos do portal."""
    resposta = firebase.ler_colecao("users")

    assert len(_documentos(resposta)) >= 30


# --- contrato da resposta de negação ----------------------------------------

def test_negacao_nao_traz_documentos_no_corpo():
    resposta = firebase.ler_colecao("eventos")
    corpo = resposta.json()

    assert "documents" not in corpo
    assert isinstance(corpo.get("error"), dict)
