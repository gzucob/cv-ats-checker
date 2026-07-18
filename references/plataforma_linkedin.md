# LinkedIn — Easy Apply, perfil e busca de recrutador

O LinkedIn tem duas dinâmicas bem separadas que costumam se confundir: (1)
o que acontece quando você se candidata a uma vaga específica (Easy Apply
ou link externo) e (2) como recrutadores encontram você navegando/buscando
no LinkedIn Recruiter, independente de qualquer candidatura. As duas
importam, mas otimizam coisas diferentes.

**Nível de confiança:** parecido com o do Indeed — misto. O comportamento
do Easy Apply (o que o empregador recebe) tem relatos consistentes de
várias fontes especializadas em carreira, mas não é documentação oficial
do LinkedIn. Os números específicos de peso do algoritmo de busca (ex:
percentuais de peso por seção) vêm de ferramentas terceiras de otimização
de perfil, que têm incentivo comercial pra exagerar a importância do que
vendem — trate os números exatos com ceticismo, mas a direção geral
(headline e cargo atual pesam muito na busca) é amplamente corroborada.

## Easy Apply: seu arquivo enviado geralmente é o que chega

Diferente do Indeed (onde "Aplicar com Currículo Indeed" substitui seu
arquivo por uma versão genérica gerada da plataforma), no Easy Apply do
LinkedIn, quando você anexa um arquivo de currículo à candidatura, é esse
arquivo que costuma ir para o ATS ou caixa de entrada do empregador —
não uma versão reformatada a partir do seu perfil. Ou seja, a rubrica
padrão de parseabilidade desta skill (`references/rubrica_pontuacao.md`)
se aplica normalmente ao arquivo que você sobe no Easy Apply, igual
aconteceria com um upload direto no site da empresa.

Mesmo assim, o recrutador também vê um resumo do seu perfil público junto
com a candidatura (foto, headline, formação, lista de habilidades) — a
leitura do currículo anexado, segundo relatos de quem acompanha o
processo do lado do recrutador, tende a ser secundária: o perfil é visto
primeiro, e o arquivo só é aberto se o perfil não deixar claro o
suficiente. Isso quer dizer que otimizar só o arquivo e deixar o perfil
do LinkedIn fraco ou desatualizado deixa valor na mesa.

## Perfil público vs. currículo anexado em "Configurações de candidatura"

Existem dois lugares diferentes pra colocar um arquivo de currículo no
LinkedIn, com implicações de privacidade bem diferentes:

- **Seção "Destaque" (Featured) do perfil:** público, qualquer pessoa que
  visita seu perfil pode abrir. Não recomendado se o currículo tiver
  informação que você não quer exposta livremente (telefone pessoal,
  endereço, etc.).
- **Configurações de candidatura (Job Application Settings):** privado,
  o arquivo só é compartilhado no momento em que você de fato se
  candidata a uma vaga via Easy Apply — não fica visível navegando o
  perfil.

Se o objetivo é só facilitar candidaturas rápidas sem expor o arquivo
publicamente, a segunda opção é a mais segura.

## Busca de recrutador (LinkedIn Recruiter): outra dinâmica, separada da candidatura

Recrutadores que usam o LinkedIn Recruiter buscam por palavras-chave
(frequentemente busca booleana — combinando termos com E/OU) contra o
texto do perfil, não contra um currículo anexado. As seções que mais
pesam nessa busca, segundo múltiplas fontes de otimização de perfil, são
o **headline** (título logo abaixo do nome) e o **cargo atual** — ou seja,
um headline genérico ("Estudante" ou só o cargo sem contexto) desperdiça
o espaço de maior peso pra aparecer em buscas. Perfis completos
(experiência detalhada, habilidades listadas, atividade recente) também
tendem a rankear melhor que perfis incompletos ou parados.

Isso é conceitualmente parecido com o Currículo Indeed (busca passiva,
independente de candidatura) e com o campo Habilidades da Gupy (embora a
mecânica de busca booleana do LinkedIn Recruiter seja mais parecida com
uma busca de banco de dados tradicional do que com o ranqueamento por IA
da Gaia).

## Como conduzir a análise quando o usuário menciona LinkedIn

1. Pergunte se a dúvida é sobre uma **candidatura específica** (Easy
   Apply) ou sobre o **perfil em si** (visibilidade geral pra
   recrutadores) — a resposta muda dependendo disso.
2. Para candidatura via Easy Apply com arquivo anexado: a rubrica padrão
   de parseabilidade desta skill se aplica normalmente ao arquivo — trate
   como um upload direto de ATS.
3. Para otimização de perfil/visibilidade: foque em headline e resumo do
   cargo atual (onde entram as palavras-chave de maior peso), completude
   do perfil e lista de habilidades — isso não é avaliado pelo script de
   análise de arquivo desta skill, que só olha documentos PDF/DOCX, não o
   perfil web. Se o usuário quiser ajuda otimizando o texto do headline
   ou do resumo do perfil, isso é um trabalho de redação, não de análise
   de arquivo — pode ajudar normalmente, só deixando claro que é uma
   frente diferente da pontuação de ATS.
4. Se o usuário perguntar onde colocar o arquivo de currículo, lembre da
   diferença entre "Destaque" (público) e "Configurações de candidatura"
   (privado, só usado ao se candidatar).
