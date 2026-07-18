# Gupy — como a análise de ATS muda nessa plataforma

A Gupy é uma das plataformas de candidatura mais usadas no Brasil, e o jeito
dela funcionar é fundamentalmente diferente de um ATS tradicional que faz
parsing de um PDF enviado pelo candidato. Se o usuário mencionar Gupy —
ou perguntar sobre o "score" da Gupy, "Gaia", ou colar um arquivo baixado
do próprio cadastro da Gupy — jogue fora a lógica de "o parser lê o PDF" e
use o que está aqui em vez disso. Aplicar a rubrica de parseabilidade
(tabelas, colunas, fontes) a um arquivo exportado da Gupy é enganoso: esse
arquivo não é o que a IA da Gupy avalia.

## O que a Gaia (IA da Gupy) realmente analisa

Segundo a documentação oficial da Gupy, os agentes de IA leem **somente
dois campos** do cadastro da pessoa candidata: **Habilidades** e
**Experiência**. Eles comparam esses dois campos com os requisitos que a
empresa definiu para aquela vaga específica.

Explicitamente **não** entram na análise: nome, e-mail, CPF, endereço,
dados demográficos ou qualquer informação fora desses dois campos
estruturados. Ou seja, preocupações de privacidade sobre CPF/endereço em um
currículo exportado da Gupy não têm relação com a pontuação — mas ainda
podem ser relevantes se esse mesmo arquivo for compartilhado fora da Gupy
(outro portal, e-mail direto para um recrutador, etc.).

## Não existe "nota geral" — é um percentual por vaga

A saída da Gaia é um percentual de 0 a 100 de aderência entre o perfil e
**aquela vaga específica**, não uma nota fixa do currículo em abstrato. Se o
usuário pedir "qual meu score na Gupy", a resposta correta é: depende da
vaga. Para dar um número real, é preciso a descrição da vaga — aí sim dá
pra simular a comparação Habilidades + Experiência contra os requisitos
dela, do jeito que a Gaia faz.

## O arquivo (PDF/DOCX) só serve para preencher o formulário

A Gupy tem um "Parser" próprio que lê um arquivo de currículo enviado
(PDF, .doc ou .docx) só para **preencher automaticamente os campos do
formulário** — a empresa recrutadora nunca vê esse arquivo, só os campos
estruturados que ele preencheu (e que o candidato revisou). Isso significa
que um PDF "bonito" ou tecnicamente perfeito não ajuda em nada além de
facilitar esse preenchimento inicial — o que importa de fato é o que ficou
nos campos depois da revisão manual.

Recomendações da própria Gupy para esse preenchimento automático funcionar
bem (relevantes se o usuário ainda for montar o currículo/atualizar o
cadastro):

- Prefira arquivo em `.doc`/`.docx` a PDF — a Gupy afirma que PDFs às vezes
  são lidos como imagem, o que atrapalha a leitura. Se for enviar PDF
  mesmo assim, o modelo exportado do LinkedIn tem melhor taxa de acerto
  porque a Gaia foi treinada especificamente nesse formato.
- Uma coluna só, sem imagens, seções em blocos separados com títulos claros.
- **Nunca coloque datas dentro da descrição das atividades.** A Gupy avisa
  que isso pode ser interpretado pela Gaia como uma experiência adicional
  distinta, criando um bloco fantasma e desorganizando o cadastro. A data
  deve ficar só no campo dedicado, ao lado do cargo.
- Sempre revisar campo a campo depois do preenchimento automático — o
  parser não é 100% preciso e não deixa o currículo "mais atrativo"
  sozinho, só copia o que está no arquivo.

## O campo Habilidades: até 30 no perfil, só 3 por candidatura

A pessoa candidata cadastra até 30 habilidades no perfil geral. Na hora de
se candidatar a uma vaga específica, ela escolhe **apenas 3** para
destacar naquela candidatura — dá pra ordenar por relevância (arrastar) e
adicionar uma descrição curta de como aplicou cada uma.

Implicações práticas:

- As 30 habilidades do perfil devem cobrir o leque mais amplo possível do
  que a pessoa realmente domina, porque isso define o universo de opções
  disponível na hora de escolher as 3 por vaga.
- As 3 escolhidas devem mudar por vaga, com base nos requisitos daquela
  vaga específica — não é pra usar sempre as "3 favoritas" fixas.
- Segundo relatos de especialistas em otimização para Gupy (não é
  documentação oficial, trate com confiança um degrau abaixo do blog da
  Gupy), o maior peso do algoritmo estaria na **descrição das
  experiências**, não nas tags de habilidade isoladas. Ou seja, as
  habilidades marcadas funcionam melhor como reforço de palavras-chave que
  já aparecem espalhadas no texto da experiência — não como substituto
  de ter esse vocabulário técnico nas descrições.

## Outros pontos do fluxo da Gupy

- Só existe **um currículo por conta** — não dá pra manter currículos
  totalmente diferentes por vaga. A recomendação da própria Gupy é montar
  o currículo base pensando no cargo que a pessoa mais quer, e usar a
  seleção de habilidades (e as respostas às perguntas de "dados
  adicionais" específicas de cada vaga, quando existirem) para ajustar por
  candidatura.
- Empresas podem configurar **critérios eliminatórios** (ex: exigir CNH)
  que reprovam automaticamente no cadastro se a pessoa não atender — isso
  é configurado pela empresa, não é decisão da IA.
- Escreva no idioma da vaga: a Gaia compara o texto da vaga com o do
  currículo e não traduz — currículo em português para vaga em português,
  currículo em inglês para vaga em inglês.

## Como conduzir a análise quando o usuário menciona Gupy

1. Pergunte se ele tem uma vaga específica em mente — sem isso, só dá pra
   avaliar a qualidade geral dos campos Habilidades/Experiência, não um
   percentual real de match.
2. Avalie o texto de Experiência (não a formatação do PDF) pela densidade
   de palavras-chave técnicas relevantes, verbos de ação e resultados
   quantificados — isso é o que carrega mais peso.
3. Confira se há datas dentro da descrição das atividades (erro comum e
   específico da Gupy) e recomende tirar.
4. Se houver uma vaga, extraia os requisitos dela e sugira quais 3
   habilidades (dentre as que a pessoa tem) mais aderem a essa vaga
   específica, e onde reforçar essas palavras-chave na descrição da
   experiência se ainda não estiverem lá.
5. Não aplique a rubrica de parseabilidade de arquivo (tabelas, colunas,
   fontes) como fator decisório — mencione seu resultado só como nota de
   rodapé, deixando claro que ela não influencia o score da Gupy, e que
   segue relevante apenas se esse mesmo arquivo for usado em outro portal.
