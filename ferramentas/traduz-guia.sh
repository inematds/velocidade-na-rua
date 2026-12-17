#!/usr/bin/env bash
# guia/index.html -> guia/en/ e guia/es/ pelo tradutor central (assinatura). Uso: ferramentas/traduz-guia.sh [en|es]
cd "$(dirname "$0")/.." || exit 1
for l in ${1:-en es}; do
  L=$([ $l = en ] && echo "inglês" || echo "espanhol da América Latina")
  mkdir -p guia/$l
  { echo "Traduza o HTML abaixo para $L. Devolva o documento HTML inteiro, com a mesma estrutura, CSS, JS, ids, âncoras, URLs, comandos, números e o nome do projeto 'Velocidade na Rua'. Traduza title, meta description, menu, títulos, textos, alt, aria-label, legendas, rodapé e o pedido para a IA dentro do bloco de cópia. Troque <html lang=\"pt-BR\"> por lang=\"$l\". Caminhos assets/x viram ../assets/x; banner.jpg vira banner-$l.jpg e banner-grade.jpg vira banner-grade-$l.jpg. No seletor de idioma: <a href=\"../\">PT</a><a class=\"on\" aria-current=\"true\" href=\"./\">$(echo $l|tr a-z A-Z)</a> e o outro idioma em ../<outro>/. Links para PLAYBOOK.md viram PLAYBOOK.$l.md e README.md vira README.$l.md. Use ponto decimal no inglês. Responda só com o HTML, sem cerca em volta."; echo; cat guia/index.html; } | inema-traduz > /tmp/guia.$l.html
  if grep -q "</html>" /tmp/guia.$l.html; then sed -n '/<!doctype\|<!DOCTYPE/,$p' /tmp/guia.$l.html > guia/$l/index.html; echo "guia $l ok"; else echo "guia $l FALHOU"; fi
done
