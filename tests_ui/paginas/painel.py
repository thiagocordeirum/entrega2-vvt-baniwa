"""Page Object da área restrita (/admin/...) — RF-09 e RF-10."""

from selenium.webdriver.common.by import By

from tests_ui.paginas.base import PaginaBase


class PaginaPainel(PaginaBase):
    caminho = "/admin"

    # Atributo estrutural do componente de menu lateral. Preferido ao texto
    # porque o site aplica text-transform: uppercase por CSS -- o DOM guarda
    # "Gestão de Equipe", e um seletor pelo texto visível não casaria.
    MENU_LATERAL = (By.CSS_SELECTOR, "[data-sidebar]")
    SAIR = (By.XPATH, "//*[contains(text(),'Sair do Sistema')]")
    CARREGANDO = (By.XPATH, "//*[contains(text(),'Carregando')]")

    # Título próprio de cada tela interna, usado para provar que a tela foi
    # de fato renderizada para um visitante sem sessão.
    TITULOS = {
        "/admin/eventos": "EVENTOS DA EQUIPE",
        "/admin/perfil": "MEU PERFIL",
        "/admin/meus-horarios": "DISPONIBILIDADE",
    }

    def painel_renderizado(self):
        """True se o layout interno (menu lateral) está na tela."""
        return self.existe(self.MENU_LATERAL)

    def titulo_interno_visivel(self, rota):
        titulo = self.TITULOS.get(rota)
        return titulo is not None and titulo in self.texto_da_pagina

    def preso_em_carregamento(self):
        return self.existe(self.CARREGANDO, segundos=2)
