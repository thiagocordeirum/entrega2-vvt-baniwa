#!/usr/bin/env bash
# Compila o relatorio com o TeX Live instalado no diretorio do usuario (TinyTeX).
set -e
export PATH="$HOME/bin:$HOME/.TinyTeX/bin/x86_64-linux:$PATH"
cd "$(dirname "$0")"
latexmk -pdf -interaction=nonstopmode relatorio.tex
cp -f relatorio.pdf EntregaUnica_Baniwa_TestesAutomatizados_BajaUEA.pdf
echo
echo "PDF: $(pwd)/EntregaUnica_Baniwa_TestesAutomatizados_BajaUEA.pdf"
echo "erros: $(grep -c '^! ' relatorio.log 2>/dev/null || echo 0)"
