# Acervo de certificados

O acervo reúne cópias públicas revisadas de certificados. Cursos, NRs e licenças, reconhecimentos e certificados de idiomas continuam nas fichas do perfil. Quando há imagem cadastrada, a ficha leva ao item no acervo. As duas páginas do acervo usam o mesmo cadastro e compartilham as imagens.

## Prepare a cópia pública

1. Guarde o original em `dados-pessoais/` ou `intake/documentos/`. Essas pastas estão fora do Git.
2. Revise a face do certificado e os metadados. Retire identificadores desnecessários, assinaturas, códigos de consulta e QR codes que revelem dados privados. Cubra as áreas na cópia, exporte uma imagem rasterizada sem camadas e sem metadados e reabra o arquivo exportado para conferir. Tudo em `static/` pode ser baixado por URL.
3. Crie uma pasta com o ID do certificado dentro de `static/media/certificados/`. Para o ID `nr-exemplo`, grave a miniatura em `static/media/certificados/nr-exemplo/mini.webp` e a cópia ampliada em `static/media/certificados/nr-exemplo/ampliada.webp`. Exporte imagens estáticas e use como metas até 50 KB e 500 KB, respectivamente. Aumente a qualidade se o texto da cópia ampliada ficar difícil de ler. A miniatura carrega conforme entra na tela. O navegador solicita a imagem ampliada ao abrir o link.
4. Confira o conteúdo do QR code e o resultado da consulta oficial. Quando a finalidade do código for incerta ou a consulta expuser dados privados, cubra o código na cópia e omita o link individual. Confira os QR codes que forem mantidos, decodificando a imagem ampliada e comparando com o original. No primeiro lote, o responsável autorizou manter os QR codes oficiais do IFRS e do Sebrae com o CPF coberto nas imagens. No segundo lote, as cópias foram publicadas com os códigos de consulta omitidos. Em PDFs assinados, identifique o WebP como cópia visual e indique onde validar a assinatura do PDF original.

## Cadastre o certificado

Em `content/profile/profile.json`, adicione um item à lista `certificados` e aponte `registro_id` para o ID de uma ficha já existente. Use `licencas` para NRs e licenças, `cursos` para cursos, `reconhecimentos` para menções e premiações ou `idiomas` para um item em `idiomas[].certificacoes`. Um mesmo registro pode ter mais de uma evidência com IDs diferentes.

Exemplo fictício de um item vinculado a uma licença existente de ID `licenca-exemplo`:

```json
{
  "id": "nr-exemplo",
  "tipo": "licencas",
  "registro_id": "licenca-exemplo",
  "largura": 480,
  "altura": 320,
  "alt": {
    "pt-BR": "Cópia revisada do certificado fictício de treinamento",
    "en-US": "Reviewed copy of the sample training certificate"
  },
  "emissao": "2026-11-20"
}
```

`largura` e `altura` são as dimensões reais da **miniatura** em pixels. O título vem da ficha. Para cursos, idiomas e reconhecimentos, o acervo usa a data ou o ano da ficha quando disponível. Informe `emissao` se houver uma data de emissão própria. Use `emissor`, `validade` e `verificacao_url` somente quando confirmados. Use datas no formato `AAAA`, `AAAA-MM` ou `AAAA-MM-DD`. Para traduzir o nome do emissor, use um mapa com `pt-BR` e `en-US`, como no campo `alt`. Use uma página pública oficial em HTTPS para a verificação e siga a revisão de privacidade da etapa anterior.

O site fornece rótulos padrão em português e inglês. Se precisar alterar um rótulo, adicione apenas os campos desejados ao objeto `certificates` no arquivo do idioma em `content/ui/`. Por exemplo, `"certificates": {"title": "Documentos"}` altera apenas o título do acervo.

## Confira antes de enviar

1. Rode `python -m src.cli build` e `python -m src.cli validate`. Os comandos verificam o cadastro, a estrutura dos arquivos WebP e sinalizam arquivos sem certificado cadastrado na pasta pública do acervo. A legibilidade, os metadados e os dados ocultados são conferidos na revisão das imagens.
2. Rode `python -m src.cli serve` e abra `/pt-BR/certificados.html` e `/en/certificados.html`. Abra a ficha, siga o link e confira se a cópia ampliada é legível no celular. Verifique a ordem dos títulos, o foco e o link oficial quando houver.
3. Rode `python -m src.cli build --check` e registre a alteração no [histórico](../CHANGELOG.md). Ao renovar uma NR, use outro ID para a nova emissão. Para retirar um item, retire a entrada e as duas cópias públicas associadas. Antes de enviar um lote, confira o tamanho de `static/` e a legibilidade das cópias.

As imagens do acervo são independentes dos PDFs dos currículos.
