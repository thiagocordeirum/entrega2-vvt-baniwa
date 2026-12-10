"""Testes de unidade do mapa de rotas (suporte/rotas.py).

O módulo sob teste codifica o requisito RF-09 da Entrega 1: as rotas sob
/admin só podem ser alcançadas por usuário autenticado, e as telas de gestão
só por papéis autorizados. A suíte de UI usa este mapa para parametrizar os
testes de controle de acesso, de modo que a regra fique escrita num lugar só.

Oráculo: Tabela 1 e requisito RF-09 do relatório da Entrega 1.
"""

import pytest

from suporte import rotas

pytestmark = pytest.mark.unidade


# --- classificação das rotas (RF-09) ----------------------------------------

@pytest.mark.parametrize(
    "rota",
    ["/", "/equipe", "/subsistemas", "/historico", "/processo-seletivo", "/contato", "/login"],
)
def test_rotas_do_site_institucional_sao_publicas(rota):
    assert rotas.classificar(rota) == rotas.PUBLICA


@pytest.mark.parametrize(
    "rota",
    ["/admin", "/admin/horarios-equipe", "/admin/processo-seletivo"],
)
def test_telas_de_gestao_sao_protegidas_por_papel(rota):
    assert rotas.classificar(rota) == rotas.PROTEGIDA_POR_PAPEL


@pytest.mark.parametrize(
    "rota",
    ["/admin/eventos", "/admin/perfil", "/admin/meus-horarios"],
)
def test_telas_operacionais_do_membro_sao_identificadas(rota):
    assert rotas.classificar(rota) == rotas.OPERACIONAL


def test_rota_fora_do_mapa_e_inexistente():
    assert rotas.classificar("/pagina-que-nao-existe") == rotas.INEXISTENTE


# --- regra de acesso (RF-09) ------------------------------------------------

@pytest.mark.parametrize(
    "rota",
    [
        "/admin",
        "/admin/horarios-equipe",
        "/admin/processo-seletivo",
        "/admin/eventos",
        "/admin/perfil",
        "/admin/meus-horarios",
    ],
)
def test_toda_rota_do_painel_exige_sessao(rota):
    """RF-09: sem exceção — é justamente a exceção que o DEF-001 denuncia."""
    assert rotas.exige_sessao(rota) is True


@pytest.mark.parametrize("rota", ["/", "/contato", "/login"])
def test_rota_publica_nao_exige_sessao(rota):
    assert rotas.exige_sessao(rota) is False


@pytest.mark.parametrize("rota", ["/administrativo", "/admins", "/adminfoo/bar"])
def test_rota_que_apenas_comeca_com_admin_nao_pertence_ao_painel(rota):
    """O prefixo precisa terminar em barra, ou /administrativo entraria.

    Lacuna encontrada por mutation testing: o mutante que trocava
    `PREFIXO_PAINEL + "/"` por `PREFIXO_PAINEL` sobrevivia a' suite.
    """
    assert rotas.exige_sessao(rota) is False
    assert rotas.destino_esperado_sem_sessao(rota) == rota


def test_sem_sessao_toda_rota_do_painel_deve_levar_ao_login():
    for rota in rotas.rotas_do_painel():
        assert rotas.destino_esperado_sem_sessao(rota) == "/login"


def test_sem_sessao_rota_publica_permanece_nela_mesma():
    assert rotas.destino_esperado_sem_sessao("/contato") == "/contato"


# --- inventário usado pela suíte de UI --------------------------------------

def test_painel_tem_as_seis_rotas_mapeadas_na_entrega_1():
    assert len(rotas.rotas_do_painel()) == 6


def test_rotas_do_painel_nao_repete_entradas():
    painel = rotas.rotas_do_painel()
    assert len(painel) == len(set(painel))
