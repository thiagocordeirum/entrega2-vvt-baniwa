"""Página base: tudo que todo Page Object precisa.

Nenhuma espera fixa (`time.sleep`) é usada em lugar nenhum da suíte. Toda
sincronização passa por `WebDriverWait` com uma condição explícita, que é o
que torna os testes rápidos quando o sistema responde e estáveis quando ele
demora.
"""

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from suporte import config


class PaginaBase:
    #: Caminho da página dentro do sistema; cada subclasse define o seu.
    caminho = "/"

    def __init__(self, navegador):
        self.navegador = navegador
        self.espera = WebDriverWait(navegador, config.ESPERA_UI)

    # --- navegação ----------------------------------------------------------

    def abrir(self, caminho=None):
        self.navegador.get(config.url(caminho or self.caminho))
        return self

    @property
    def caminho_atual(self):
        """Caminho da URL corrente, sem origem, query nem fragmento."""
        url = self.navegador.current_url
        sem_origem = url.replace(config.BASE_URL, "", 1)
        return sem_origem.split("?")[0].split("#")[0] or "/"

    # --- consultas ----------------------------------------------------------

    def elemento(self, seletor):
        """Espera o elemento existir no DOM e devolve."""
        return self.espera.until(EC.presence_of_element_located(seletor))

    def elemento_visivel(self, seletor):
        return self.espera.until(EC.visibility_of_element_located(seletor))

    def clicar(self, seletor):
        self.espera.until(EC.element_to_be_clickable(seletor)).click()

    def existe(self, seletor, segundos=3):
        """True se o elemento aparece dentro do prazo; False sem levantar."""
        try:
            WebDriverWait(self.navegador, segundos).until(
                EC.presence_of_element_located(seletor)
            )
            return True
        except TimeoutException:
            return False

    def esperar_caminho(self, caminho):
        """Aguarda o roteador assentar no caminho indicado."""
        self.espera.until(lambda _: self.caminho_atual == caminho)
        return self

    def esperar_texto(self, texto, seletor=(By.TAG_NAME, "body")):
        """Aguarda um texto aparecer; devolve True/False sem levantar."""
        try:
            self.espera.until(EC.text_to_be_present_in_element(seletor, texto))
            return True
        except TimeoutException:
            return False

    def esperar_um_dos_textos(self, opcoes):
        """Aguarda qualquer um dos textos aparecer; devolve o que apareceu.

        Serve para telas cuja carga termina em mais de um desfecho possível
        (dados, vazio ou erro): esperar pelo desfecho, e não por um prazo
        fixo, é o que mantém o teste rápido e não-frágil.
        """
        try:
            self.espera.until(
                lambda _: any(texto in self.texto_da_pagina for texto in opcoes)
            )
        except TimeoutException:
            return None
        texto_atual = self.texto_da_pagina
        return next((texto for texto in opcoes if texto in texto_atual), None)

    @property
    def texto_da_pagina(self):
        return self.elemento((By.TAG_NAME, "body")).text
