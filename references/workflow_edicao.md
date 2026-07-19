# Workflow para editar o currículo (não só analisar)

Esta skill existe primeiro para *analisar*. Editar o arquivo é uma
segunda etapa, separada, que só acontece quando o usuário pede
explicitamente (ver a seção "Não edite o currículo por conta própria" no
SKILL.md principal). Este arquivo documenta *como* editar bem, uma vez
que a autorização já foi dada — para que cada edição futura siga o mesmo
padrão de qualidade, em vez de reinventar a abordagem toda vez.

## 0. Confirme a autorização antes de tocar no arquivo

Mesmo com uma recomendação já aceita na conversa, confirme especificamente
que o usuário quer que *você* aplique a mudança agora (versus só querer
saber o que fazer). Se ele disse algo como "faz sentido, pode implementar"
ou "corrige", isso conta como autorização. Se a mensagem foi só uma
pergunta ("o que você acha?"), responda mas não edite ainda.

## 1. Prefira as ferramentas certas para o formato do arquivo

- **DOCX**: use a skill `docx` (outra skill disponível no Cowork) como
  referência de processo — ela documenta o fluxo correto: `unzip` do
  arquivo, rodar `scripts/merge_runs.py` para consolidar `<w:r>`
  fragmentados (o Word quebra o mesmo texto visual em vários runs por
  causa de spell-check e revisões — isso confundiu uma análise nesta
  própria conversa até checarmos o XML bruto), editar `word/document.xml`
  diretamente, e validar com `scripts/office/validate.py` antes de
  finalizar. Para ajustes finos de formatação por trecho (negrito, cor,
  tamanho de fonte de uma parte específica de uma linha) ou para
  preservar/recolorir um hyperlink existente, manipular o XML
  diretamente (via `python-docx` + `docx.oxml` ou edição direta do XML)
  costuma ser mais confiável do que tentar fazer tudo pela API de alto
  nível do `python-docx`, que não expõe hyperlinks nem sempre remove
  runs do jeito esperado.
- **PDF**: use a skill `pdf` para edições estruturais. Currículos em PDF
  geralmente vêm de uma exportação (Word, Canva, plataforma) — se o
  usuário quer mudar o conteúdo, geralmente é melhor editar a fonte
  (DOCX) e reexportar do que editar o PDF diretamente.

## 2. Use uma entrada existente do próprio currículo como molde

Currículos bem formatados já estabelecem um padrão visual (negrito +
tamanho + cor para cargo/empresa, itálico + cinza para datas, etc.).
Antes de formatar uma entrada nova ou corrigida, inspecione a formatação
real (nível de *run*, não só o texto) de uma entrada equivalente já
existente e replique exatamente — tamanho de fonte, negrito, cor
(incluindo valores hex), itálico. Isso evita inconsistências visuais que
document a olho nu (e que também podem sinalizar pra um ATS que a seção
não seguiu o mesmo padrão das outras). Vale inspecionar também:

- Se a entrada é hyperlink (`<w:hyperlink r:id="...">`) — não jogue fora
  um link existente sem querer ao reescrever o texto.
- Se data e título estão no mesmo parágrafo (quebra de linha manual,
  `<w:br/>`) ou em parágrafos separados — currículos bem estruturados
  tendem a ser consistentes nisso entre todas as entradas de experiência;
  se uma entrada nova quebra esse padrão, vale corrigir para o mesmo
  formato das outras.

## 3. Verifique visualmente antes de entregar

Depois de editar, converta para PDF e renderize como imagem para
conferir visualmente — não confie só na leitura do texto extraído, porque
formatação (negrito, cor, alinhamento) não aparece nela:

```bash
# Linux / macOS
soffice --headless --convert-to pdf --outdir <pasta_saida> <arquivo.docx>
pdftoppm -png -r 150 <arquivo.pdf> <prefixo_pagina>

# Windows (LibreOffice — caminho padrão de instalação)
"C:\Program Files\LibreOffice\program\soffice.exe" --headless --convert-to pdf --outdir <pasta_saida> <arquivo.docx>
pdftoppm -png -r 150 <arquivo.pdf> <prefixo_pagina>
```

Depois leia a imagem gerada (`Read` na página relevante) para confirmar
visualmente que ficou como esperado, comparando lado a lado com a entrada
usada como molde.

## 4. Rode a extração de sinais de novo

Depois da edição confirmada visualmente, rode `scripts/analyze_resume.py`
no arquivo final e confira que nenhum sinal regrediu (nova tabela
introduzida sem querer, fonte não padrão nova, etc.) e que os sinais que
motivaram a edição de fato melhoraram. Isso fecha o ciclo: editar sem
reconferir é como recomendar uma mudança sem saber se ela funcionou.

## 5. Entregue o arquivo final

Apresente o arquivo editado ao usuário (não apenas descreva a mudança em
texto) e resuma objetivamente o que foi alterado e por quê — sem reexplicar
tudo que já foi discutido na conversa.
