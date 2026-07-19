# Rubrica de pontuação — Compatibilidade com ATS

Pontuação total: 100 pontos, divididos em 5 categorias. Use o JSON do
`analyze_resume.py` como evidência objetiva para as categorias 1, 2 e 3.
Para as categorias 4 e 5, leia o texto extraído e julgue pelo conteúdo.

Não trate isso como uma fórmula rígida de somar/subtrair pontos exatos —
é um guia para calibrar se cada categoria está forte, mediana ou fraca.
O que importa de verdade é o diagnóstico e as recomendações, não o número
em si.

## 1. Parseabilidade e formato (30 pts)

O que mais derruba um currículo em um ATS é o parser simplesmente não
conseguir ler o conteúdo corretamente. Isso é binário: ou o ATS lê ou não lê.

- `provavel_pdf_escaneado_ou_imagem = true` → problema grave. Se o PDF é
  uma imagem, o ATS não extrai nenhum texto. Zerar a maior parte destes pontos.
- `possui_tabelas = true` → risco alto. ATS mais rígidos (Taleo, iCIMS)
  embaralham o conteúdo de tabelas ou pulam células inteiras.
- `provavel_layout_multicoluna = true` → risco alto. Colunas lado a lado
  são serializadas fora de ordem (linha 1 col A, linha 1 col B, linha 2 col A...),
  misturando cargo com habilidade, datas com empresas, etc.
- `possui_caixas_de_texto = true` (DOCX) → risco alto. Texto dentro de caixa
  de texto/formas flutuantes fica fora do fluxo principal e muitos parsers
  simplesmente ignoram esse conteúdo.
- `fontes_nao_padrao` não vazio → risco leve a moderado, dependendo de quão
  exótica é a fonte. Fontes decorativas podem gerar caracteres ilegíveis.
- `possui_cabecalho_com_conteudo` / `possui_rodape_com_conteudo = true` → risco
  moderado quando informação importante (nome, telefone, e-mail) só aparece
  ali. Muitos parsers ignoram cabeçalho/rodapé. Em PDF, a detecção é
  heurística (baseada em coordenadas verticais e repetição em ≥2 páginas)
  e menos confiável que em DOCX — um `false` em PDF não descarta a
  possibilidade de header/footer.

## 2. Estrutura e seções (20 pts)

- `secoes_padrao_encontradas` — o ATS procura por títulos de seção conhecidos
  para categorizar o conteúdo (experiência, educação, habilidades etc.).
  Currículos com títulos criativos ("Minha Jornada", "Trajetória") em vez de
  títulos padrão fazem o parser tratar a seção inteira como texto genérico,
  perdendo a categorização.
- `datas.multiplos_estilos_de_data = true` — formatos de data inconsistentes
  dificultam o cálculo automático de tempo de experiência e podem gerar
  gaps de carreira "fantasmas".
- Verifique também, lendo o texto, se a ordem é cronológica reversa (mais
  recente primeiro) — é o padrão que a maioria dos ATS espera.

## 3. Informações de contato e identificação (10 pts)

- `contato.emails_encontrados` e `contato.telefones_encontrados` vazios no
  corpo do texto (mesmo que existam no cabeçalho) é um problema real: muitos
  ATS descartam cabeçalho/rodapé, então o recrutador pode nunca ver esse
  contato. Em PDF, se `possui_cabecalho_com_conteudo` for `false`, considere
  que o contato pode estar no cabeçalho mesmo assim — a detecção é menos
  confiável que em DOCX.
- Nome completo deve aparecer no início do corpo do documento, não apenas
  em cabeçalho/imagem.

## 4. Correspondência de palavras-chave (25 pts)

- **Se o usuário forneceu a descrição da vaga**: extraia os termos-chave da
  vaga (hard skills, ferramentas, certificações, cargos, siglas do setor) e
  compare com o texto do currículo. Liste o que está presente e o que está
  faltando. ATS reais rankeiam currículos por densidade de correspondência
  de palavras-chave — currículos sem os termos exatos da vaga costumam ser
  descartados mesmo quando o candidato tem a experiência equivalente descrita
  com outras palavras.
- **Se não houver vaga**: avalie a qualidade geral da seção de habilidades —
  ela lista competências relevantes e específicas (não apenas genéricas como
  "trabalho em equipe")? Termos técnicos estão escritos por extenso E com a
  sigla comum (ex: "Search Engine Optimization (SEO)"), já que alguns ATS
  buscam por correspondência exata? Neste caso, a nota desta categoria é
  uma estimativa — inclua no relatório final um aviso de que a pontuação
  pode mudar significativamente com uma descrição de vaga real, já que a
  correspondência de palavras-chave é o maior peso da avaliação.

## 5. Qualidade do conteúdo (15 pts)

- Uso de marcadores (bullet points) em vez de parágrafos longos nas
  experiências — `marcadores.caracteres_de_marcador_usados` mostra se há
  marcadores; `marcadores.usa_marcadores_arriscados` sinaliza símbolos que
  parsers mais rígidos podem não reconhecer como marcador (viram lixo textual).
- Verbos de ação no início das frases ("Liderei", "Implementei", "Reduzi")
  em vez de descrições passivas ("Responsável por...").
- Conquistas quantificadas (números, percentuais, valores) em vez de
  apenas listar responsabilidades.
- Extensão adequada: geralmente 1 página para quem tem até ~10 anos de
  experiência, até 2 páginas para sêniors — isso é julgamento por
  `contagem_palavras` combinado com número de páginas (PDF) ou densidade
  do texto (DOCX).

## Como apresentar o resultado

Para cada categoria, dê uma nota qualitativa (Forte / Mediano / Fraco) e
explique o porquê em 1-2 frases, citando o sinal específico que embasa a
avaliação. Depois some para uma pontuação geral aproximada (0-100) e dê
uma lista priorizada de correções — comece pelos problemas de categoria 1
(parseabilidade), porque são os que mais custam caro: se o parser não lê o
currículo, nada mais importa. Se a análise foi feita sem vaga específica,
inclua um aviso final de que a pontuação é orientativa e pode mudar
significativamente ao ser comparada com uma descrição de vaga real.
