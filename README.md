# cv-ats-checker

Uma skill para IA que analisa a compatibilidade de um currículo/CV (PDF ou
DOCX) com sistemas ATS (Applicant Tracking Systems) — os softwares que
triagem currículos automaticamente antes que um recrutador humano os veja.
Funciona com qualquer modelo de IA que tenha acesso a ferramentas similares
(bash, leitura/escrita de arquivos, web fetch).

## O que ela faz

- Extrai sinais estruturais objetivos do arquivo (tabelas, colunas,
  caixas de texto, PDF escaneado, fontes não padrão, conteúdo em
  cabeçalho/rodapé, seções padrão, consistência de datas, marcadores,
  contato no corpo do texto) via um script Python — não depende só de
  leitura de texto, porque formatação que "parece" limpa visualmente pode
  esconder problemas de parsing.
- Pontua o currículo de 0 a 100 em cinco categorias (parseabilidade,
  estrutura, contato, palavras-chave, qualidade de conteúdo), combinando
  os sinais objetivos do script com leitura de conteúdo.
- Cobre plataformas de candidatura com fluxo próprio, onde a lógica de
  pontuação de ATS tradicional não se aplica direto:
  - **Gupy**: a IA (Gaia) só analisa os campos Habilidades e Experiência
    do perfil, não faz parsing de um arquivo enviado — a pontuação é um
    percentual por vaga, não uma nota fixa.
  - **Indeed**: o candidato escolhe entre usar o "Currículo Indeed"
    (perfil estruturado, que gera uma versão simplificada pro
    empregador) ou subir um arquivo próprio (que costuma ir intacto).
  - **LinkedIn**: no Easy Apply, o arquivo enviado geralmente chega
    intacto ao empregador; separadamente, a busca de recrutador depende
    do texto do perfil público (headline e cargo atual pesam muito).
  - **Qualquer outra plataforma**: quando o usuário informa um link da
    vaga, a skill identifica o ATS automaticamente pelo domínio da URL,
    checa se já existe uma referência em `references/`, e se não existir,
    dispara um subagent para pesquisar como a plataforma funciona e
    criar a referência na hora — sem precisar de tabela fixa.
- Compara o currículo com uma vaga específica — texto colado, arquivo ou
  link — categorizando requisitos em obrigatórios, desejáveis e
  comportamentais, e apontando o que está presente, ausente ou coberto
  por adjacência.
- Compara duas versões de um currículo e gera um relatório do que mudou,
  salvo automaticamente em `historico_comparacoes/` dentro da própria
  pasta da skill.
- Ajuda a escrever um resumo/apresentação específico de uma candidatura
  (ex: campo "Apresente-se" da Gupy) — só quando pedido explicitamente.
- Documenta um processo consistente para editar o currículo quando
  autorizado (nunca edita sem permissão explícita): usar uma entrada
  existente como molde de formatação, verificar visualmente convertendo
  para PDF antes de entregar, e reconferir com o script de análise.

## Estrutura do repositório

```
cv-ats-checker/
├── SKILL.md                        # instruções principais da skill
├── scripts/
│   ├── analyze_resume.py           # extrai sinais estruturais de um PDF/DOCX
│   └── compare_versions.py         # compara duas versões e gera relatório .md
├── references/
│   ├── rubrica_pontuacao.md        # rubrica de pontuação (0-100, 5 categorias)
│   ├── plataforma_gupy.md          # como a Gupy/Gaia avalia candidatos
│   ├── plataforma_indeed.md        # Currículo Indeed vs. upload de arquivo
│   ├── plataforma_linkedin.md      # Easy Apply vs. busca de recrutador
│   ├── comparacao_com_vaga.md      # processo de comparação com uma vaga
│   ├── workflow_edicao.md          # como editar o currículo com qualidade
│   ├── resumo_por_vaga.md          # ajuda com texto de apresentação por vaga
│   └── plataforma_*.md             # referências criadas dinamicamente pelo
│                                   # subagent quando o usuário traz uma
│                                   # plataforma nova (via URL ou menção)
└── historico_comparacoes/          # relatórios gerados por compare_versions.py
```

## Como instalar

Esta skill segue o formato de
[Skills](https://docs.claude.com/en/docs/claude-code/skills) — funciona em
qualquer produto que suporte esse formato (Claude Code, Claude Agent SDK,
Cowork, Claude.ai, OpenCode, entre outros).

**No Cowork ou Claude.ai:**

1. Baixe o repositório como `.zip` (ou clone) e compacte a pasta
   `cv-ats-checker/` de volta em um arquivo `.skill` (é só um `.zip` com
   outra extensão), **ou** baixe diretamente uma release já empacotada
   deste repositório, se houver uma disponível.
2. Envie o arquivo `.skill` na conversa e clique em "Save skill" quando a
   opção aparecer.

**No Claude Code ou terminais similares (OpenCode, etc.):**

1. Clone este repositório (ou copie a pasta `cv-ats-checker/`) para dentro
   da pasta de skills do seu projeto ou perfil (`.claude/skills/`).
2. A skill é carregada automaticamente na próxima sessão — o modelo aciona
   ela sozinho quando o pedido é sobre revisar currículo, compatibilidade
   com ATS, ou vagas de emprego. Se a plataforma não tiver uma referência
   prévia, ela é criada automaticamente por um subagent de pesquisa.

**Via URL do repositório:**

Se o seu modelo de IA tiver acesso a internet (web fetch), basta colar a
URL do repositório e pedir para ele instalar:

> https://github.com/gzucob/cv-ats-checker
> Instale esta skill para mim.

O modelo vai baixar os arquivos, criar a pasta correta e configurar
automaticamente.

## Dependências

Os scripts em `scripts/` precisam de Python 3 com `pdfplumber` e
`python-docx` instalados:

```bash
pip install pdfplumber python-docx
```

No Windows, use `python` em vez de `python3`. O script detecta o encoding
do terminal automaticamente (resolve `UnicodeEncodeError` no cp1252).

Para o fluxo de edição de currículo (`references/workflow_edicao.md`),
também é útil ter o LibreOffice (`soffice`) e o Poppler (`pdftoppm`)
disponíveis, usados para converter e conferir visualmente o resultado.
No Windows, o LibreOffice pode estar em
`"C:\Program Files\LibreOffice\program\soffice.exe"`.

## Limitações

- A pontuação é uma estimativa educada, não uma simulação de um ATS real
  específico — sistemas diferentes (Workday, Taleo, iCIMS, Greenhouse,
  Gupy, etc.) se comportam de formas diferentes entre si.
- As informações sobre Gupy, Indeed e LinkedIn misturam documentação
  oficial com fontes especializadas de terceiros; os arquivos de
  referência indicam o nível de confiança de cada afirmação.
- Referências dinâmicas (criadas por subagent durante o uso) dependem de
  informação pública e podem estar desatualizadas ou incompletas. São
  temporárias — se você atualizar a skill, elas serão perdidas. Para
  preservar, versione a pasta `references/` em um repositório próprio.
- Feita e testada em português brasileiro; currículos em outros idiomas
  podem precisar de ajustes nas listas de seções/datas reconhecidas em
  `scripts/analyze_resume.py`.

## Licença

Sinta-se livre para usar, adaptar e redistribuir.
