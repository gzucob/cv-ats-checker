# Comparação estruturada com uma vaga

Sem uma vaga, esta skill só consegue avaliar compatibilidade geral com
ATS. Quando o usuário fornece uma vaga (colada, em arquivo, ou por link),
vale a pena ir além de uma leitura solta e seguir um processo consistente
— isso evita comparações superficiais e torna o relatório reproduzível
entre vagas diferentes.

## 1. Obtenha o texto da vaga

- **Texto colado**: use direto.
- **Arquivo**: leia normalmente.
- **Link**: busque o conteúdo antes de prosseguir. Tente `web_fetch`
  primeiro; se a página voltar só com menu/rodapé e sem a descrição real
  da vaga (comum em páginas que carregam o conteúdo via JavaScript), isso
  é sinal de página renderizada no cliente — escale para as ferramentas do
  Claude in Chrome (`navigate` + `get_page_text`) em vez de insistir no
  fetch. Se nada funcionar, peça pro usuário colar o texto.
- Se a vaga estiver em uma plataforma coberta por uma referência
  específica desta skill (Gupy, Indeed, LinkedIn), note isso — pode mudar
  como o "match" é calculado de verdade (ex: Gupy usa só os campos
  Habilidades + Experiência, não o arquivo).
- Verifique também se a vaga ainda está com candidaturas abertas, quando
  essa informação estiver disponível na página — se estiver encerrada,
  avise o usuário; a análise ainda é útil como calibração, mas ele não
  deve tentar se candidatar àquela vaga específica.

## 2. Extraia os requisitos em categorias

Não trate a vaga como um bloco de texto único — separe em:

- **Obrigatórios (hard filters)**: o que a vaga descreve como exigência
  clara ("é necessário", "obrigatório", certificações específicas,
  ferramentas nomeadas). Esses são os que mais derrubam uma candidatura se
  ausentes.
- **Desejáveis/diferenciais**: o que aparece como "seria bacana se",
  "seria um diferencial", "seria um plus" — importam menos, mas ajudam no
  desempate.
- **Perfil comportamental**: soft skills e traços de personalidade que a
  vaga pede — normalmente não são verificáveis por palavra-chave exata,
  mas valem menção se o currículo já demonstra isso através de exemplos
  concretos (não bastam adjetivos soltos).
- **Contexto prático**: senioridade esperada, modelo de trabalho
  (presencial/híbrido/remoto), localização, idioma da vaga (importante:
  se a vaga está em outro idioma, o currículo deveria estar no mesmo
  idioma — isso vale tanto para leitura humana quanto para IA de matching
  como a Gaia da Gupy, que não traduz).

## 3. Compare com o currículo/perfil do candidato

Para cada requisito obrigatório e desejável, classifique como:

- **Presente e evidenciado**: aparece no currículo com contexto real (não
  só a palavra solta — ex: "Python" aparecendo dentro de uma descrição de
  projeto real conta mais do que só numa lista de tags).
- **Presente mas fraco**: a palavra-chave aparece, mas sem evidência de
  profundidade ou aplicação prática.
- **Ausente, mas coberto por adjacência**: o requisito exato não aparece,
  mas a vaga já sinaliza abertura para equivalentes (como a vaga que pedia
  PHP mas aceitava Python, que já estava fortemente presente no currículo
  analisado) — vale destacar isso em vez de simplesmente marcar como
  "faltando".
- **Ausente, sem cobertura**: risco real de filtro, principalmente se for
  um requisito obrigatório.

## 4. Monte o relatório

Estruture como:

1. Resumo de 1-2 frases: overall fit é forte, mediano ou fraco, e por quê.
2. Requisitos obrigatórios: tabela ou lista curta de presente/ausente.
3. Diferenciais: o que soma, o que falta.
4. Se a plataforma tiver um mecanismo específico de seleção (ex: as 3
   habilidades da Gupy por candidatura), sugira quais escolher para
   *esta* vaga específica, não uma lista genérica.
5. Recomendações práticas: o que ajustar no currículo (ou no que
   selecionar/destacar, dependendo da plataforma) para melhorar o
   encaixe com esta vaga.

Isso não substitui a rubrica de ATS geral (`rubrica_pontuacao.md`) —
os dois são complementares: um mede se o ATS consegue *ler* o currículo,
o outro mede se o conteúdo *combina* com esta vaga específica.
