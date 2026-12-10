"""Page Object do formulário de contato (/contato) — RF-07.

A suíte nunca conclui um envio real: o formulário dispara e-mail para a caixa
da equipe por uma API externa (Web3Forms). Os testes param na fronteira da
validação, que é onde estão os defeitos DEF-004 e DEF-005.
"""

from selenium.webdriver.common.by import By

from tests_ui.paginas.base import PaginaBase


class PaginaContato(PaginaBase):
    caminho = "/contato"

    # O formulário declara id e name em todos os campos: seletor estável.
    NOME = (By.CSS_SELECTOR, "#name")
    EMAIL = (By.CSS_SELECTOR, "#email")
    ASSUNTO = (By.CSS_SELECTOR, "#subject")
    MENSAGEM = (By.CSS_SELECTOR, "#message")
    BOTAO_ENVIAR = (By.CSS_SELECTOR, "form button[type='submit']")
    FORMULARIO = (By.CSS_SELECTOR, "form")

    CAMPOS = {"nome": NOME, "email": EMAIL, "assunto": ASSUNTO, "mensagem": MENSAGEM}

    def preencher(self, nome=None, email=None, assunto=None, mensagem=None):
        valores = {"nome": nome, "email": email, "assunto": assunto, "mensagem": mensagem}
        for campo, valor in valores.items():
            if valor is None:
                continue
            elemento = self.elemento_visivel(self.CAMPOS[campo])
            elemento.clear()
            # send_keys nao envia string vazia; o clear() ja deixou o campo vazio.
            if valor:
                elemento.send_keys(valor)
        return self

    def formulario_valido(self):
        """Veredito da validação nativa — o que o sistema aceitaria enviar.

        Espera o formulário montar antes de consultar (ver login.py).
        """
        formulario = self.elemento(self.FORMULARIO)
        return self.navegador.execute_script(
            "return arguments[0].checkValidity();", formulario
        )

    def campo_valido(self, campo):
        elemento = self.elemento(self.CAMPOS[campo])
        return self.navegador.execute_script(
            "return arguments[0].checkValidity();", elemento
        )

    def mensagem_de_validacao(self, campo):
        elemento = self.elemento(self.CAMPOS[campo])
        return self.navegador.execute_script(
            "return arguments[0].validationMessage;", elemento
        )

    def botao_de_envio(self):
        return self.elemento(self.BOTAO_ENVIAR)
