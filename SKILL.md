---
name: cv-ats-checker
description: Analisa a compatibilidade de um currículo/CV (PDF ou DOCX) com sistemas ATS (Applicant Tracking Systems) — os softwares que triagem currículos antes que um recrutador humano os veja. Use sempre que o usuário pedir para revisar, avaliar, dar feedback ou "otimizar" um currículo, perguntar se ele vai "passar pelo ATS" ou pela triagem automática, comparar o currículo com uma vaga, ou enviar um arquivo de currículo pedindo qualquer análise — mesmo sem mencionar "ATS". Cobre formatação (tabelas, colunas, caixas de texto, fontes, cabeçalhos/rodapés que o parser não lê) e conteúdo (palavras-chave, verbos de ação, resultados quantificados, seções padrão). Também cobre plataformas de candidatura com fluxo próprio — Gupy, Indeed e LinkedIn —, comparação estruturada com uma vaga específica (inclusive por link), comparação entre versões de um currículo, e ajuda com resumo/apresentação por vaga quando pedido; use para menções a Gupy, Gaia, Indeed, LinkedIn ou vagas de emprego.
---

# Analisador de compatibilidade de currículo com ATS

## Por que isso importa

A maioria das empresas de médio/grande porte usa um ATS para filtrar
currículos antes que um humano os veja. Mas "ATS" não é uma coisa só: a
grande maioria funciona fazendo parsing de um arquivo (PDF/DOCX) enviado
pelo candidato, convertendo o layout visual em texto estruturado — e é
nesse caso que problemas de formatação (tabela, coluna dupla, PDF
escaneado) derrubam candidatos com um bom perfil só porque o parser não
leu direito. Mas outras plataformas — a Gupy é o exemplo mais comum no
Brasil — funcionam de um jeito fundamentalmente diferente: o candidato
preenche campos estruturados manualmente (ou usa um arquivo só para
autopreencher esses campos, que depois são revisados), e a pontuação vem
desses campos, não de um arquivo. Por isso o primeiro passo desta skill é
sempre descobrir qual tipo de fluxo se aplica, porque a análise correta
muda bastante dependendo disso.

Dentro do fluxo "parsing direto de arquivo", a análise trata dois
problemas bem diferentes: **parseabilidade** (o ATS consegue ler isso?) e
**conteúdo** (o que está escrito é convincente e usa os termos certos?).
Um currículo pode ser ótimo no conteúdo e ainda assim falhar por causa da
formatação — por isso os dois eixos são avaliados separadamente.

## Fluxo de trabalho

### Ambiente e compatibilidade

Antes de rodar qualquer comando, detecte o ambiente de execução usando
as variáveis expostas no system prompt:

**Sistema operacional** — a variável `Platform` indica o SO
(ex.: `win32`, `linux`, `darwin`). Use-a para escolher os comandos
corretos:

| Platform | Comando Python | LibreOffice | Poppler |
|----------|---------------|-------------|---------|
| `win32` | `python` | `"C:\Program Files\LibreOffice\program\soffice.exe"` | `pdftoppm` (precisa estar no PATH) |
| `linux`, `darwin` | `python3` | `soffice` | `pdftoppm` |

Se `Platform` não estiver disponível, tente `python3` primeiro; se
falhar com "command not found", use `python`.

**Modelo de IA** — o system prompt expõe o nome do modelo
(ex.: `opencode/mimo-v2-5-free`). Isso define quais ferramentas estão
disponíveis. Modelos em terminais (OpenCode, Claude Code) têm acesso a
`bash`, `read`, `write`, `edit`, `webfetch`, `websearch`. Modelos em
interfaces web (Claude.ai, ChatGPT) podem não ter acesso direto ao
filesystem — nesse caso, instrua o usuário a rodar os scripts
manualmente e colar a saída no chat.

**Dependências Python** — antes de rodar os scripts, confirme que as
bibliotecas estão instaladas:

```bash
python -c "import pdfplumber; import docx"
```

Se falhar, instrua o usuário: `pip install pdfplumber python-docx`.

### 1. Obtenha o arquivo e o contexto

- Se o usuário anexou **um único** PDF ou DOCX, use esse arquivo.
- Se o usuário anexou **mais de um arquivo** (ex: PDF e DOCX do mesmo
  currículo, ou duas versões diferentes), **não analise automaticamente** —
  pergunte qual arquivo ele quer que seja analisado. Na mesma pergunta,
  ofereça a opção de comparar os arquivos (usando
  `scripts/compare_versions.py`), já que isso pode revelar diferenças de
  parseabilidade entre formatos (ex: o DOCX preserva listas nativas do Word
  que o PDF pode perder). Exemplo de pergunta:
  > Você enviou dois arquivos: `curriculo.pdf` e `curriculo.docx`. Qual de
  >les eu analiso? Quer também que eu compare os dois para ver se um tem
  >vantagens de formatação sobre o outro?
- Se ele colou o texto do currículo direto no chat em vez de anexar um
  arquivo, você perde a capacidade de checar formatação/parseabilidade real
  (tabelas, colunas, fontes, imagens não existem em texto puro) — avise
  disso e faça a análise possível com base apenas no conteúdo textual.
- **Descubra em qual plataforma/ATS o currículo vai ser usado**, se não
  estiver claro pelo contexto (o usuário já mencionou Gupy? Anexou um PDF
  claramente exportado de um cadastro de plataforma, com campos tipo
  "Cargo:", "Empresa:", "Conquista:"? Ou é um currículo de uso genérico
  pra aplicar via Indeed, LinkedIn, portal de empresa?). Isso não precisa
  virar uma pergunta obrigatória toda vez — só pergunte se genuinamente
  não der pra inferir e isso mudar a análise.
  - **Se for Gupy** (ou o usuário mencionar Gupy/Gaia/"score da Gupy"),
    leia `references/plataforma_gupy.md` antes de continuar — o processo
    de pontuação lá é bem diferente do resto desta skill, e aplicar a
    rubrica de parseabilidade de arquivo nesse caso é enganoso.
  - **Se for Indeed** (ou o usuário mencionar Indeed, "Currículo Indeed",
    ou estiver decidindo entre subir um arquivo e usar o perfil do
    Indeed), leia `references/plataforma_indeed.md` — lá o candidato
    escolhe entre um arquivo próprio e um perfil estruturado a cada
    candidatura, e qual escolher muda a recomendação. Diferente da Gupy, a
    rubrica padrão de parseabilidade continua valendo para o arquivo em
    si; a referência só adiciona o contexto de qual caminho escolher.
  - **Se for LinkedIn** (Easy Apply, ou dúvida entre subir um arquivo e
    usar o perfil), leia `references/plataforma_linkedin.md` — cobre a
    diferença entre candidatura (onde o arquivo enviado geralmente é o que
    chega mesmo) e busca de recrutador (que depende do texto do perfil
    público, não de arquivo).
  - Para qualquer outra plataforma (portal próprio de empresa, ATS
    corporativo tradicional) ou quando não se sabe, siga o fluxo padrão
    abaixo — é o caso mais comum e cobre a grande maioria dos ATS que
    fazem parsing direto de um arquivo enviado.
- Pergunte (ou confira se ele já mencionou) se há uma **vaga específica**
  para comparar o currículo. Não é obrigatório ter uma vaga — sem ela, a
  skill ainda faz a análise de compatibilidade geral com ATS — mas avise
  explicitamente que **a pontuação é uma estimativa sem vaga** e que o
  score pode mudar significativamente (para cima ou para baixo) quando
  comparado com uma descrição de vaga real, já que a correspondência de
  palavras-chave é o peso maior da avaliação. Se o usuário não mencionar,
  pergunte uma vez; se ele não tiver ou não quiser fornecer, siga em
  frente sem, mas inclua no relatório final um aviso de que a pontuação
  sem vaga é orientativa.
  - Se a vaga vier **por link** em vez de texto colado, ou se o pedido for
    de uma comparação mais rigorosa (requisitos obrigatórios vs.
    desejáveis, não só "bate ou não bate"), siga
    `references/comparacao_com_vaga.md` — cobre como buscar o conteúdo do
    link (com escalonamento para o Claude in Chrome se a página for
    renderizada via JavaScript) e como estruturar a comparação.

### 2. Rode a extração de sinais estruturais

Use `scripts/analyze_resume.py` para extrair sinais objetivos do arquivo.
Escolha o comando conforme detectado na seção "Ambiente e compatibilidade":

```bash
# Linux / macOS
python3 scripts/analyze_resume.py caminho/para/curriculo.pdf

# Windows
python scripts/analyze_resume.py caminho\para\curriculo.pdf
```

Se o modelo não tiver acesso a shell, peça ao usuário que rode o comando
e cole a saída (JSON) no chat.

O script devolve um JSON com fatos mecânicos — existência de tabelas,
layout em múltiplas colunas, caixas de texto, PDF escaneado (sem texto
extraível), fontes não padrão, conteúdo em cabeçalho/rodapé, seções com
títulos padrão, estilos de data usados, tipos de marcador (bullet) e
informações de contato encontradas no corpo do texto. Esse script faz o
trabalho mecânico que seria tedioso e propenso a erro fazer manualmente
(ex: detectar colunas lendo um PDF visualmente é enganoso — o texto pode
*parecer* organizado em coluna única mas estar armazenado em ordem
diferente). Trate a saída dele como evidência, não como veredito — a
interpretação e a pontuação são feitas por você, com base na rubrica.

**Encoding no Windows**: o script redireciona o stdout para UTF-8
automaticamente quando detecta cp1252 (encoding padrão do Windows),
evitando `UnicodeEncodeError` ao imprimir caracteres como setas (→),
bullets (•) ou acentos. Não é necessário setar `PYTHONIOENCODING` antes
de rodar — o próprio script resolve.

Se o arquivo for um PDF exportado de um cadastro de plataforma tipo Gupy
(ver passo 1), essa extração ainda é útil para ler o texto e checar erros
de conteúdo específicos daquela plataforma (como datas dentro da
descrição), mas os sinais de parseabilidade de arquivo (tabela, coluna,
fonte) não devem virar parte da pontuação — eles não são o que a
plataforma usa para avaliar.

Se o script falhar (arquivo corrompido, formato não suportado), tente ler
o arquivo por outros meios disponíveis antes de desistir, e avise o
usuário sobre a limitação.

### 3. Avalie usando a rubrica

Leia `references/rubrica_pontuacao.md` — ela detalha as 5 categorias de
avaliação (parseabilidade, estrutura, contato, palavras-chave, qualidade
de conteúdo), como interpretar cada campo do JSON, e como chegar a uma
pontuação de 0 a 100. Combine os sinais objetivos do script com sua própria
leitura do texto extraído (`texto_completo` no JSON) para julgar coisas que
exigem compreensão de linguagem: verbos de ação, quantificação de
resultados, relevância e correspondência semântica com a vaga (não apenas
correspondência exata de palavras).

Essa rubrica assume o fluxo padrão (parsing direto de arquivo). Para Gupy,
use o processo de avaliação descrito em `references/plataforma_gupy.md`
em vez desta rubrica — lá o que importa é o conteúdo dos campos
Habilidades e Experiência, não pontuação de formatação de arquivo.

### 4. Apresente o relatório no chat

Estruture a resposta assim:

1. **Pontuação geral** (0-100) com um resumo de 1-2 frases do veredito geral.
   Para Gupy, deixe claro que não existe uma nota fixa — a Gaia calcula um
   percentual por vaga, então sem uma vaga específica a resposta é sobre a
   qualidade geral dos campos, não um número. Se a análise foi sem vaga
   específica, inclua um aviso de que a pontuação é orientativa e pode mudar
   significativamente ao ser comparada com uma descrição de vaga real.
2. **Problemas críticos de parseabilidade**, se houver — o que pode fazer o
   ATS simplesmente não ler partes do currículo. Priorize isso porque é o
   que mais custa caro. (Não aplicável ao fluxo Gupy.)
3. **Por categoria** (as 5 da rubrica, ou os pontos equivalentes do fluxo
   Gupy): nota qualitativa (Forte/Mediano/Fraco) + explicação curta citando
   o sinal específico.
4. **Correspondência com a vaga**, se uma vaga foi fornecida: palavras-chave
   presentes vs. ausentes (no fluxo Gupy, isso inclui sugerir quais das
   habilidades cadastradas destacar para aquela vaga).
5. **Lista priorizada de recomendações** — ações concretas, ordenadas da
   mais impactante para a menos impactante.

Escreva em prosa corrida com uma lista curta apenas onde ela realmente
ajuda (ex: a lista de recomendações finais) — evite transformar o relatório
inteiro em bullets soltos.

### 5. Não edite o currículo por conta própria

Depois de entregar a análise, **aguarde instrução explícita** do usuário
antes de reescrever, reformatar ou gerar uma nova versão do currículo. A
análise é o produto principal desta skill; editar o arquivo é uma etapa
separada que o usuário pode ou não querer, e da forma que ele preferir
(pode querer ajustar só um trecho, reescrever do zero, mudar só a
formatação, etc.). Confirme especificamente que ele quer que você aplique
a mudança agora, não só que a recomendação faz sentido.

Quando a autorização vier, siga `references/workflow_edicao.md` para
*como* editar bem — cobre qual ferramenta usar por formato de arquivo
(inclusive quando envolve a skill `docx` para manipulação de `.docx`),
usar uma entrada existente do currículo como molde de formatação,
verificar visualmente convertendo para PDF/imagem antes de entregar, e
rodar `scripts/analyze_resume.py` de novo no resultado final para
confirmar que nada regrediu.

## Capacidades adicionais (sob demanda)

### Comparação entre duas versões de um currículo

Se o usuário quiser saber o que mudou entre duas versões (ou se uma
edição realmente melhorou o resultado), rode:

```bash
# Linux / macOS
python3 scripts/compare_versions.py <versao_antiga> <versao_nova>

# Windows
python scripts/compare_versions.py <versao_antiga> <versao_nova>
```

Isso gera um relatório em Markdown com a diferença dos sinais estruturais
(tabelas, seções, datas, marcadores, contato, fontes) e salva
automaticamente em `historico_comparacoes/` dentro da pasta desta skill,
com nome baseado em data/hora — assim fica um histórico de como o
currículo evoluiu ao longo do tempo. O script cobre só os sinais
mecânicos; combine com uma leitura de conteúdo e a rubrica para dar um
veredito completo de "melhorou ou piorou".

### Resumo/apresentação específico de uma vaga

Só entre nessa frente **quando o usuário pedir explicitamente** ajuda
para escrever o texto de apresentação de uma candidatura específica (ex:
o campo "Apresente-se" da Gupy, ou uma carta de apresentação) — não
ofereça isso de forma proativa ao analisar um currículo, e não presuma
que a plataforma em questão tem esse campo (nem toda tem). Quando pedido,
siga `references/resumo_por_vaga.md`.

## Limitações a comunicar quando relevante

- A pontuação é uma estimativa educada, não uma simulação de um ATS real
  específico (Workday, Taleo, iCIMS, Greenhouse etc. têm parsers com
  comportamentos diferentes entre si — e a Gupy, como descrito acima, nem
  faz parsing de arquivo para pontuação).
- PDFs "bonitos" feitos em ferramentas de design (Canva e afins) costumam
  ter o pior desempenho em ATS de parsing direto mesmo quando visualmente
  impecáveis — vale mencionar isso se o currículo aparentar ter sido feito
  assim (não se aplica ao fluxo Gupy).
- Currículo em uma página nem sempre é obrigatório, mas extensão excessiva
  para o nível de senioridade do candidato é um sinal a comentar.
- Quando a informação depender de como uma plataforma específica funciona
  por dentro (Gupy ou qualquer outra), prefira verificar em vez de
  presumir — esses sistemas mudam com frequência, e passar informação
  errada é pior do que admitir incerteza.
