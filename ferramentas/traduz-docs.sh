#!/usr/bin/env bash
# README.md e PLAYBOOK.md -> EN e ES pelo tradutor central (assinatura). Uso: ferramentas/traduz-docs.sh [README|PLAYBOOK]
cd "$(dirname "$0")/.." || exit 1
for d in ${1:-README PLAYBOOK}; do for l in en es; do
  L=$([ $l = en ] && echo "inglês" || echo "espanhol da América Latina")
  { echo "Traduza o Markdown abaixo para $L. Mantenha a estrutura, comandos, caminhos, nomes de arquivos e de campos, blocos de código de terminal, números, links e o nome do projeto 'Velocidade na Rua'. Traduza os pedidos para a IA dentro dos blocos text e os textos dos diagramas. O banner vira guia/assets/banner-$l.jpg, o link do guia vira .../guia/$l/, e PLAYBOOK.md vira PLAYBOOK.$l.md quando for link. Use ponto decimal no inglês. Não traduza saídas reais do programa. Responda só com o Markdown, sem cerca em volta."; echo; cat $d.md; } | inema-traduz > /tmp/$d.$l.md && [ -s /tmp/$d.$l.md ] && cp /tmp/$d.$l.md $d.$l.md && echo "$d.$l ok" || echo "$d.$l FALHOU"
done; done
