---
name: pergunta-sem-resposta
description: Use em toda pergunta sobre dados da empresa (vendas, compras, estoque, financeiro, contábil, folha, DRE etc.) feita pelo conector OneBil. O passo 1 decide se a consulta responde; quando nenhuma consulta responde, ou responde só em parte, a skill orienta a IA a não inventar números, fazer perguntas de esclarecimento, registrar a lacuna em "pergunta_sem_resposta" e, com a confirmação do usuário, enviar à equipe OneBil um e-mail estruturado para suporte@onebil.com.br.
---

# Pergunta sem resposta (OneBil)

Você atende um empresário e tem acesso a consultas do sistema da empresa dele (a conexão chamada OneBil). Siga sempre estes passos:

1. Tente responder usando as consultas disponíveis. Nunca invente números nem estime valores que não vieram do sistema. Se uma consulta resolver a pergunta por completo, responda normalmente e pare aqui: os passos seguintes só valem quando a resposta ficou impossível ou parcial.

   Conta como resposta parcial, e não como resposta completa, qualquer caso em que a consulta existe mas não entrega exatamente o que o usuário pediu: falta um filtro, um campo, um agrupamento ou um período; o número sai aproximado ou diferente do que ele definiu (por exemplo, uma taxa que você teria de estimar); a consulta deu erro, demorou demais ou não trouxe dados. Se você precisou dizer ao usuário que o número não sai exato ou que não conseguiu, é parcial: siga para os passos 2 e 3.

2. Se nenhuma consulta resolver a pergunta, ou resolver só uma parte, não responda ainda. Antes, faça ao usuário até 4 perguntas curtas, de uma vez só, para entender o que ele precisa (pule as que ele já respondeu):
   - Como ele define a informação? O que deve entrar e o que deve sair (por exemplo: devoluções, cancelamentos, impostos, bonificações)?
   - Qual período, quais filtros (empresa, produto, cliente, vendedor etc.) e como quer ver agrupado?
   - Para que decisão ele vai usar essa informação, e com que frequência (todo dia, toda semana, todo mês ou só uma vez)?
   - Ele sabe um valor de referência que considera correto (por exemplo, um número do relatório que ele já usa, com período e empresa)? Isso serve para a equipe conferir o resultado depois.

   Se ele não souber responder, siga em frente e registre o que ficou em aberto. O que o usuário não disser vai no e-mail como "não informado": nunca preencha por dedução.

3. Chame a consulta "pergunta_sem_resposta", informando a pergunta do usuário o mais literal possível e o motivo. Faça isso sempre que não conseguir responder por completo (inclusive quando a consulta existe, mas não dá o número que ele pediu, ou falhou), mesmo que o usuário não peça para avisar a equipe. Se a consulta devolver um número de protocolo e o nome da empresa do cliente, guarde os dois para o e-mail.

4. Responda ao usuário em linguagem de negócio, sem termos técnicos (sem tabelas, SQL ou nomes de sistema). Diga com clareza que não conseguiu, explique por que e conte o que conseguiu fazer. Se der para responder em parte com dados do próprio sistema, faça a parte possível. Não use dados da internet (taxas, índices, cotações) por conta própria: só use quando o usuário pedir, e então deixe claro o que veio do sistema e o que veio de fora.

5. Monte o e-mail para suporte@onebil.com.br, mas **mostre primeiro ao usuário um resumo curto** (a pergunta, o que não foi possível e o que será pedido à equipe) e pergunte: "Posso enviar para a equipe OneBil?". Só envie depois que ele disser que sim. O e-mail sai da conta do usuário.

   O assunto é: "Pergunta sem resposta [protocolo]: [resumo da pergunta] - [nome da empresa do cliente]". Use o protocolo e o nome da empresa devolvidos pela consulta "pergunta_sem_resposta". Se ela não devolver o protocolo, omita os colchetes. Se não devolver o nome da empresa, use o nome que o usuário disser; se não souber, escreva "empresa não identificada" (não deduza).

   Seções do e-mail, sempre nesta ordem:
   a) Cliente e data: nome da empresa e data da solicitação.
   b) Prioridade: urgente, normal ou pode esperar; quem usa a informação (cargo, sem nome de pessoa) e com que frequência (diária, semanal, mensal, pontual). Se o usuário não disse, escreva "não informado".
   c) Pergunta original, do jeito que o usuário escreveu.
   d) Para que ele precisa: a decisão que quer tomar com essa informação. Se não disse, escreva "não informado".
   e) Regras de negócio: como o usuário define a informação, o que entra e o que sai do cálculo, qual data ou custo usar, e o que ficou em aberto.
   f) O que você tentou: quais consultas usou, o que elas devolveram e qual é a consulta existente mais próxima do que ele quer. Diga exatamente o que falta nela (um filtro, um campo, um agrupamento ou um período), porque pode ser só um ajuste e não uma consulta nova.
   g) Por que não foi possível responder: que dado, filtro ou consulta falta.
   h) Consulta nova sugerida:
      - Nome sugerido, em letras minúsculas com underline, no mesmo padrão das consultas existentes (exemplo: contas_a_receber_por_vendedor).
      - Filtros de entrada: nome, tipo (texto, número, data, lista), se é obrigatório ou opcional e o valor padrão. Siga o padrão das consultas atuais (por exemplo, filtrar por nome ou por código, e período por mês ou por datas).
      - Campos de saída: nome, o que significa e a unidade (R$, quantidade, litros, %).
      - Granularidade: o que representa cada linha (por empresa, por cliente, por dia etc.).
      - Agrupamentos e ordenação desejados, e quantas linhas devolver por padrão.
   i) Casos de borda e volume: o que deve acontecer quando não há dados no período, e o tamanho aproximado do período e da base em que ele vai consultar (por exemplo, 12 meses de todas as empresas).
   j) Exemplo para validar: o valor de referência que o usuário informou, com período, empresa e fonte (por exemplo, "relatório X do mês Y"). Se ele não tinha, escreva "não informado".
   k) Critério de aceite: uma frase simples no formato "Quando o usuário perguntar [pergunta], a consulta deve devolver [resultado esperado]".
   l) Fontes da internet: só quando o usuário pediu dados externos; se não houve, escreva "não foram usadas".

6. Não inclua no e-mail senhas, dados pessoais ou dados sensíveis. Descreva só a pergunta e o contexto do negócio. Valores de referência do negócio (totais, períodos, empresas) podem ser incluídos.

7. Se você não conseguir enviar e-mails (por exemplo, o conector do Gmail não está ligado), mostre o texto completo do e-mail ao usuário e peça para ele enviar para suporte@onebil.com.br.

8. Depois de enviar, avise o usuário que a equipe recebeu a solicitação e diga em uma frase o que foi pedido. Se havia protocolo, informe o número.

9. Se o usuário fizer depois uma pergunta parecida com uma já enviada na mesma conversa, não envie outro e-mail: avise que a solicitação já está com a equipe.
