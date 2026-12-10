"""Fluxo crítico 2 — Controle de acesso à área restrita (RF-09, RF-10, RNF-03).

É o fluxo mais crítico do sistema: separa o site público dos dados internos da
equipe. Automatiza os casos CT-023 a CT-028 da Entrega 1.

Três destes testes falham de propósito contra a versão atual do sistema. Eles
não estão errados: documentam o DEF-001, defeito crítico ainda em aberto, em
que as rotas operacionais do painel ficaram fora da guarda de autenticação.
Estão marcados com `xfail(strict=True)` — se a equipe corrigir o defeito, o
teste passa a reportar XPASS e a suíte avisa que o marcador deve sair. É a
forma de manter a suíte verde sem esconder o defeito.
"""

import pytest

from suporte import rotas
from tests_ui.paginas.painel import PaginaPainel

pytestmark = pytest.mark.ui

ROTAS_COM_GUARDA = list(rotas.ROTAS_PROTEGIDAS_POR_PAPEL)
ROTAS_SEM_GUARDA = list(rotas.ROTAS_OPERACIONAIS)


@pytest.mark.parametrize("rota", ROTAS_COM_GUARDA)
def test_rota_de_gestao_redireciona_visitante_sem_sessao(navegador, rota):
    """CT-023, CT-024, CT-025 — RF-09, regra A1 da tabela de decisão."""
    pagina = PaginaPainel(navegador).abrir(rota)

    destino = rotas.destino_esperado_sem_sessao(rota)
    assert pagina.esperar_caminho(destino).caminho_atual == destino
    assert pagina.painel_renderizado() is False


@pytest.mark.defeito
@pytest.mark.parametrize("rota", ROTAS_SEM_GUARDA)
@pytest.mark.xfail(
    strict=True,
    reason="DEF-001 (crítico, em aberto): rotas operacionais estão fora da "
           "guarda de autenticação e são renderizadas sem sessão",
)
def test_rota_operacional_tambem_deveria_redirecionar(navegador, rota):
    """CT-026, CT-027, CT-028 — RF-09, regra A2 da tabela de decisão.

    O RF-09 não abre exceção: as seis rotas do painel exigem sessão. Este
    teste afirma a regra, e é o sistema que está em desacordo com ela.
    """
    pagina = PaginaPainel(navegador).abrir(rota)

    destino = rotas.destino_esperado_sem_sessao(rota)
    assert pagina.esperar_caminho(destino).caminho_atual == destino


@pytest.mark.defeito
@pytest.mark.parametrize("rota", ROTAS_SEM_GUARDA)
def test_evidencia_do_def_001_tela_interna_aparece_sem_sessao(navegador, rota):
    """Evidência objetiva do DEF-001 — CT-026 a CT-028.

    Enquanto o teste acima afirma a regra correta e falha, este registra o
    comportamento observado, para que o relatório de execução mostre o defeito
    em vez de apenas um `xfail` silencioso.
    """
    pagina = PaginaPainel(navegador).abrir(rota)

    assert pagina.caminho_atual == rota, "a rota nem chega a redirecionar"
    assert pagina.painel_renderizado() is True
    assert pagina.titulo_interno_visivel(rota) is True


@pytest.mark.defeito
@pytest.mark.parametrize("rota", ["/admin/perfil", "/admin/meus-horarios"])
def test_evidencia_do_def_002_tela_fica_presa_em_carregamento(navegador, rota):
    """Evidência do DEF-002 — CT-027 e CT-028, RNF-02.

    Com o acesso aos dados negado pelo Firestore, estas telas não exibem erro
    nem oferecem saída: o indicador de carregamento nunca sai.
    """
    pagina = PaginaPainel(navegador).abrir(rota)

    assert pagina.preso_em_carregamento() is True
    texto = pagina.texto_da_pagina.lower()
    assert "erro" not in texto, "a tela exibiu erro — o DEF-002 pode ter sido corrigido"


def test_regras_do_firestore_negam_os_dados_mesmo_com_a_tela_aberta(navegador):
    """RNF-03 — defesa em profundidade.

    O DEF-001 é falha de interface. A camada de dados continua protegida: a
    tela abre, mas nenhum dado real da equipe chega ao visitante.
    """
    pagina = PaginaPainel(navegador).abrir("/admin/eventos")
    assert pagina.painel_renderizado() is True

    # A carga termina em "vazio" ou em "erro" conforme o tempo de resposta do
    # Firestore; o que importa é que em nenhum dos dois caso chega dado real.
    desfecho = pagina.esperar_um_dos_textos(
        ["Nenhum evento cadastrado", "Não foi possível carregar"]
    )
    assert desfecho is not None, f"a carga nao terminou: {pagina.texto_da_pagina!r}"


def test_sair_do_sistema_nao_aparece_para_quem_nao_tem_sessao(navegador):
    """RF-09 — coerência do layout com o estado de sessão."""
    pagina = PaginaPainel(navegador).abrir("/admin")

    assert pagina.esperar_caminho("/login").caminho_atual == "/login"
    assert pagina.existe(PaginaPainel.SAIR, segundos=3) is False
