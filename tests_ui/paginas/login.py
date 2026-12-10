"""Page Object da área do membro (/login) — RF-08."""

from selenium.webdriver.common.by import By

from tests_ui.paginas.base import PaginaBase


class PaginaLogin(PaginaBase):
    caminho = "/login"

    # Seletores por tipo de campo e por tipo de botão: estáveis a mudanças de
    # texto, de classe CSS e de posição no formulário.
    CAMPO_EMAIL = (By.CSS_SELECTOR, "form input[type='email']")
    CAMPO_SENHA = (By.CSS_SELECTOR, "form input[type='password']")
    BOTAO_ACESSAR = (By.CSS_SELECTOR, "form button[type='submit']")
    FORMULARIO = (By.CSS_SELECTOR, "form")

    AVISO_FALHA = "FALHA NA AUTENTICAÇÃO"
    AVISO_SUCESSO = "ACESSO AUTORIZADO"

    def preencher(self, email, senha):
        campo_email = self.elemento_visivel(self.CAMPO_EMAIL)
        campo_email.clear()
        campo_email.send_keys(email)
        campo_senha = self.elemento_visivel(self.CAMPO_SENHA)
        campo_senha.clear()
        campo_senha.send_keys(senha)
        return self

    def enviar(self):
        self.clicar(self.BOTAO_ACESSAR)
        return self

    def entrar(self, email, senha):
        return self.preencher(email, senha).enviar()

    # --- validação nativa do navegador (sem ida ao servidor) ----------------

    def formulario_valido(self):
        """Veredito da validação nativa do HTML para o estado atual.

        Espera o formulário existir antes de consultar: num aplicativo de
        página única o documento chega antes do React montar a tela, e
        consultar cedo demais devolveria null.
        """
        formulario = self.elemento(self.FORMULARIO)
        return self.navegador.execute_script(
            "return arguments[0].checkValidity();", formulario
        )

    def mensagem_de_validacao(self, seletor):
        campo = self.elemento(seletor)
        return self.navegador.execute_script(
            "return arguments[0].validationMessage;", campo
        )

    # --- resultado ----------------------------------------------------------

    def esperar_falha_de_autenticacao(self):
        return self.esperar_texto(self.AVISO_FALHA)

    def houve_sucesso(self):
        return self.AVISO_SUCESSO in self.texto_da_pagina
