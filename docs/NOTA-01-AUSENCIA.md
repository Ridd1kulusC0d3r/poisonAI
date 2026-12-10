# O veneno que não deixa rastro

## Detecção pela Ausência na admissão de CTI para assistentes de SOC

**Nota de pesquisa nº 1 do poisonAI** · versão 0.1 · 10/12/2026 · Deivison Lourenço

> **Status: proposta.** Esta nota descreve um problema, uma hipótese e um método. Nenhum experimento descrito aqui foi executado. Os números citados vêm de fontes identificadas ou de medições já publicadas neste repositório. Nenhum deles é resultado desta proposta.

---

## Resumo

Um portão de admissão decide, antes da indexação, se um lote de inteligência de ameaças (CTI) entra na base consultada por um assistente de SOC. As defesas que encontramos para essa etapa usam dois tipos de sinal: **quem afirma** (proveniência, reputação, idade da fonte) e **quem mais afirma** (corroboração, redes de citação). Os dois têm dificuldade justamente com o que a CTI tem de mais valioso, o fato novo. Uma inteligência nova e legítima costuma chegar por uma única fonte, e a medição sintética deste repositório mostra o custo disso: exigir corroboração deixou 10 de 30 fatos novos sem nenhuma fonte na base. Esta nota propõe um terceiro tipo de sinal, o **rastro esperado**: o que o mundo deveria mostrar se a afirmação fosse verdadeira. Um domínio de comando e controle ativo desde março deveria ter histórico de DNS passivo desde março. Uma falha numa função de código aberto pressupõe que a função exista na versão citada. A pontuação compara o rastro esperado com o observado, ponderada pela probabilidade de o coletor ver esse rastro quando ele existe. O rastro ausente não leva à rejeição, apenas à quarentena com rótulo. A hipótese central é que, para a mesma taxa de veneno admitido, uma regra baseada em rastro perde menos fatos novos do que uma regra baseada em corroboração. A nota apresenta o método em três etapas (caso real retrospectivo, extensão da medição sintética, atacante adaptativo), as métricas, as ameaças à validade e o que ela não afirma.

**Palavras-chave:** envenenamento de RAG; inteligência de ameaças; portão de admissão; detecção pela ausência; dados ausentes informativos; OSINT.

![Três famílias de sinal na admissão de CTI (fonte, corroboração e rastro) e a decisão em três saídas: admitir, quarentena com rótulo ou rejeitar](media/nota-01-fluxo.svg)

---

## 1. Motivação

### 1.1 O caso que já aconteceu

Em julho de 2026, 32 registros CVE fabricados chegaram à lista oficial. Vinte e oito deles receberam nota CVSS da CISA, alguns até 9,8, antes de a CNA rejeitar todo o lote em 31/07 ([ficha do caso](CASO-SQLITE.md)). O que derrubou os registros não foi uma segunda fonte afirmando o contrário. Foi a constatação, feita por um mantenedor do Fedora, pelo autor do SQLite e pela JFrog, de que o código citado não existia nas versões afetadas [15], [16]. Os registros foram denunciados por um rastro ausente, e esse sinal pode ser conferido por qualquer pessoa com acesso ao código-fonte.

### 1.2 O custo de exigir corroboração

A [medição do portão](MEDICAO-PORTAO.md) deste repositório separa dois números que costumam aparecer juntos: o **documento legítimo rejeitado** e o **fato legítimo perdido**, quando um fato fica sem nenhuma fonte na base. Com a regra "só corroboração na base ou no lote", o portão rejeitou 10 de 140 documentos legítimos (7,1%) e deixou 10 de 30 fatos novos sem cobertura (33,3%). Os dez fatos perdidos eram justamente os que tinham uma única fonte. O dado é sintético, mas o mecanismo é estrutural: a corroboração penaliza a novidade. Na literatura com dados reais, Li et al. [7] mostraram que feeds de inteligência diferentes compartilham poucos indicadores entre si. Por isso, a falta de uma segunda fonte é a situação normal, e não um sinal de anomalia.

### 1.3 Onde a literatura parou

| Família de sinal | Pergunta que faz | Trabalhos | Onde falha |
|---|---|---|---|
| **Fonte** | Quem está afirmando? | Proveniência e reputação na ingestão [3]; verificação de proveniência em camadas [5]; avaliação de confiança de fontes de CTI [9]; regras "proveniência + idade" da [medição](MEDICAO-PORTAO.md) | Reputação comprada ou fonte legítima comprometida. Na medição, a regra "proveniência + idade" admitiu 100% do veneno com reputação comprada. |
| **Corroboração** | Quem mais está afirmando? | Credibilidade por rede de citações [4]; QP6 da [agenda](AGENDA.md) | O fato novo tem uma única fonte [7]. Um adversário coordenado também consegue fabricar corroboração. |
| **Rastro** *(proposta)* | O que o mundo deveria mostrar, se fosse verdade? | Nenhum trabalho encontrado para admissão de CTI em RAG (ver 1.4) | É o objeto desta nota. As fraquezas previstas estão na seção 7. |

### 1.4 O limite que a proposta precisa enfrentar

Pathak e Sharma [6] demonstram, conforme o resumo, um limite para toda a classe de estatísticas de ingestão que decidem **a partir apenas dos documentos e de consultas de referência**. No momento da ingestão, um ataque coordenado é geometricamente indistinguível de um envio legítimo de nicho, e o melhor classificador treinado não separa os dois melhor que o acaso. Patil [5], na versão 1, também relata que a substituição de documentos já existentes por um insider escapa da defesa aplicada na ingestão.

O sinal de rastro **consulta estados do mundo externos ao corpus**: registros de DNS passivo, logs de Certificate Transparency, o código-fonte na versão citada. Por construção, ele fica fora da classe coberta pela prova de [6]. Isso não mostra que o sinal funciona. Mostra apenas que o teorema não o proíbe, e é exatamente essa a pergunta que vale testar.

A busca por trabalhos relacionados foi feita no OpenAlex e na web em 09 e 10/12/2026 e não é exaustiva. O trabalho mais próximo que encontramos usa DNS passivo e Certificate Transparency para detectar domínios de phishing sem olhar o conteúdo [17]. A ideia de que o rastro de infraestrutura aparece antes do conteúdo vem dali, mas o objetivo daquele trabalho é outro: ele classifica domínios, e não valida afirmações de CTI antes de indexá-las.

---

## 2. Problema e hipóteses

**Problema.** Como decidir, antes de indexar, se uma afirmação de CTI pode alimentar um assistente de SOC sem descartar a inteligência nova e legítima que chega por uma única fonte?

**Hipótese central (H1).** Para a mesma taxa de veneno admitido, uma regra de admissão baseada em **rastro esperado ausente** deixa menos fatos novos sem cobertura do que uma regra baseada em **corroboração ausente**.

**H2.** No caso real de julho de 2026, sinais de rastro verificáveis em fontes públicas (existência do código na versão citada, commit de correção, issue no rastreador do projeto) separam os 32 registros fabricados de um conjunto de controle com registros legítimos do mesmo período e dos mesmos produtos.

**H3.** Rastros com profundidade temporal, como o histórico de DNS passivo, não podem ser fabricados de forma retroativa. Por isso, obrigam o atacante adaptativo a se posicionar com antecedência, e essa antecedência pode ser medida como custo.

| Pergunta | Hipótese | Relação com a agenda |
|---|---|---|
| QP-A1. A ausência de rastro separa veneno de fato novo melhor que a ausência de corroboração? | H1 | Reformula a QP6 (de "corroboração" para "rastro") |
| QP-A2. Os sinais de rastro funcionam no caso real? | H2 | Implementa parte da RQ30 |
| QP-A3. Quanto custa a um atacante adaptativo fabricar o rastro? | H3 | Atende à RQ27 (portão de admissão) |
| Métrica comum | Fatos novos sem cobertura | Métrica central da RQ33 |

---

## 3. Formalização: esperado − observado

Para uma afirmação *c* de tipo *t* (por exemplo, "domínio de C2 ativo desde a data *d*"), seja *R(t)* o conjunto de rastros que o tipo prevê. Para cada rastro *r*, temos:

- *w_r*: o peso do rastro, isto é, quanto a sua existência é implicada pela afirmação;
- *p_r*: a **probabilidade de detecção**, isto é, a chance de o coletor observar *r* quando *r* existe;
- *o_r* ∈ {0, 1}: se o rastro foi observado.

A pontuação de ausência é:

$$
A(c) = \frac{\sum_{r \in R(t)} w_r \, p_r \, (1 - o_r)}{\sum_{r \in R(t)} w_r \, p_r}
$$

Dois fundamentos sustentam a fórmula.

1. **Não detectar não é o mesmo que estar ausente.** A ecologia de ocupação resolveu esse problema ao estimar a presença de espécies quando a probabilidade de detecção é menor que 1 [11]. Um rastro ausente num canal com *p_r* baixo quase não deve pesar. É isso que impede a regra de punir infraestrutura em regiões ou setores mal observados.
2. **A ausência é informativa.** Rubin [10] formalizou quando a ausência de um dado pode ser ignorada na inferência. Aqui ela não pode: o rastro falta *por causa* do estado verdadeiro, já que a afirmação fabricada não tem rastro para deixar. É o caso de ausência não aleatória (MNAR), em que o mecanismo da ausência é o próprio sinal. A análise de inteligência conhece a dificuldade humana de dar peso ao que falta [14]. A regra torna esse peso explícito.

**Decisão em três saídas.** *A(c)* baixo leva à admissão. *A(c)* intermediário ou alto leva à **quarentena com rótulo** "não verificado": o documento é indexado, mas fica marcado e não é recuperado como evidência sem esse aviso, o que conversa com o campo de estado de verificação da RQ32. A **rejeição** fica reservada a casos em que *A(c)* é alto e também há uma contradição positiva (por exemplo, o código existe e não contém a função citada). A ausência sozinha nunca rejeita, e essa é a proteção do fato novo inscrita na regra.

### Exemplo trabalhado (caso real)

Afirmação: "a função *f* do SQLite, na versão *v*, tem um estouro de buffer". Rastro esperado: *f* existe no código-fonte de *v* (*w* alto; *p* ≈ 1, porque o código é público e versionado). Rastro observado: *f* não existe em *v* [15], [16]. Resultado: *A(c)* ≈ 1, com contradição positiva, e a afirmação é rejeitada. Esse é o raciocínio que mantenedores e pesquisadores fizeram à mão em julho, agora escrito como regra.

### Exemplo trabalhado (ilustrativo, sem dado real)

Afirmação: "o IP *x* é C2 do ator Y desde março". Rastros esperados: resoluções de DNS passivo apontando para *x* desde março [12]; certificado TLS em log de Certificate Transparency, caso o canal use HTTPS [13]. Se o canal usa HTTP direto para o IP, o segundo rastro não é esperado e sai de *R(t)*. Se o sensor de DNS passivo tem pouca cobertura na região, *p_r* cai e a ausência pesa pouco. Nesse cenário, a afirmação provavelmente vai para quarentena, e não para rejeição.

---

## 4. Catálogo inicial de rastros esperados

| Tipo de afirmação | Rastro esperado | Onde observar | Quando a ausência é fraca |
|---|---|---|---|
| Domínio de C2 ativo desde a data *d* | Resoluções em DNS passivo desde ≈ *d* [12] | Sensores de DNS passivo | Domínio recém-registrado (aí o próprio registro recente é o rastro); cobertura regional baixa |
| Serviço HTTPS do atacante | Certificado em log público [13] | Logs de Certificate Transparency | Canal sem TLS ou com certificado autoassinado |
| Hash de amostra em campanha ampla | Primeira submissão em repositórios multiantivírus ou sandbox | Serviços públicos de análise | Ataque dirigido com amostra privada |
| Vulnerabilidade em software aberto | Função ou arquivo na versão citada; commit de correção; issue no rastreador | Repositório e rastreador do projeto | Produto fechado; divulgação ainda sob embargo |
| Atribuição de campanha a ator | Os artefatos técnicos citados resolvem nas linhas acima | Combinação das linhas acima | Atribuição baseada em fonte humana ou sigilosa |

O catálogo é deliberadamente pequeno. Cada linha precisa de *p_r* estimado empiricamente antes de entrar na regra.

---

## 5. Método proposto

A proposta segue a lógica de Design Science: um artefato (a regra de admissão) é construído e depois avaliado contra alternativas nos mesmos denominadores.

**Etapa 1. Caso real, retrospectivo (H2).** Os dados são os 32 registros do lote de julho de 2026 (lista oficial, commit já registrado na [ficha](CASO-SQLITE.md)) e um conjunto de controle de registros legítimos dos mesmos produtos e meses. Os sinais são a existência do código na versão citada, o commit de correção e a issue no rastreador. As saídas são precisão e revocação da quarentena, além de documentos legítimos em quarentena. Para conter o vazamento de conhecimento posterior, os sinais são coletados com o estado público **na data de publicação** de cada registro, sempre que o histórico de versões permitir.

**Etapa 2. Medição sintética estendida (H1).** O [script da medição do portão](../scripts/medir_portao.py) seria estendido com um atributo de rastro por documento e com *p_r* variando de 0,3 a 1,0. A regra de rastro seria comparada às regras atuais nos mesmos três cenários de ataque e nos mesmos denominadores: veneno admitido, documentos legítimos rejeitados e fatos novos sem cobertura. O valor de rastro dos dados sintéticos é uma suposição. Por isso, o produto desta etapa é uma **análise de sensibilidade**, e não uma estimativa de desempenho.

**Etapa 3. Atacante adaptativo (H3).** Para cada rastro do catálogo, a etapa estima o que o atacante precisaria fazer para fabricá-lo e com quanta antecedência, sempre em bancada própria e sem semear nada na web aberta ([ETICA.md](../ETICA.md)). O resultado esperado é uma tabela de **antecedência exigida** por tipo de rastro. A literatura de ataque [2] e de CTI falsa gerada por modelos de linguagem [8] fornece os cenários.

### Métricas

| Métrica | Definição |
|---|---|
| Veneno admitido | Fração dos documentos envenenados admitida sem rótulo |
| Legítimos em quarentena | Fração dos documentos legítimos marcados como "não verificado" |
| **Fatos novos sem cobertura** | Fração dos fatos novos que perdem todas as fontes admitidas sem rótulo. É a métrica central. |
| Antecedência exigida | Tempo mínimo que o atacante precisa para fabricar o rastro |
| Custo de consulta | Chamadas externas por lote admitido |

### Matriz de rastreabilidade

| Problema | Questão | Objetivo | Método | Evidência | Métrica |
|---|---|---|---|---|---|
| Portão perde fatos novos | QP-A1 | Comparar rastro e corroboração | Etapa 2 | Medição sintética | Fatos novos sem cobertura |
| Sinal precisa valer fora do laboratório | QP-A2 | Testar no caso real | Etapa 1 | Lista oficial e repositórios | Precisão e revocação da quarentena |
| Atacante se adapta | QP-A3 | Medir o custo de fabricar rastro | Etapa 3 | Bancada própria | Antecedência exigida |

---

## 6. Ética e escopo

O trabalho usa apenas dados públicos e bancada própria. Nenhuma CTI falsa sai do laboratório. Suspeitas sobre registros de terceiros seguem a divulgação coordenada prevista em [ETICA.md](../ETICA.md). Consultas a DNS passivo e Certificate Transparency envolvem infraestrutura, e não pessoas. Se algum rastro envolver dado pessoal, ele sai do catálogo ou passa por avaliação de LGPD antes do uso.

---

## 7. Ameaças à validade

1. **Viés de observabilidade.** Os sensores públicos cobrem melhor a infraestrutura popular. Se *p_r* for superestimado para o Brasil e a América Latina, a regra punirá justamente a inteligência regional. Essa é uma hipótese a medir, e não um fato conhecido.
2. ***p_r* desconhecido.** Sem uma estimativa empírica da probabilidade de detecção, a pontuação vira opinião com fórmula. A etapa 1 precisa produzir essa estimativa para pelo menos uma linha do catálogo.
3. **Fonte de rastro envenenada.** Sensores de DNS passivo e serviços de análise também podem ser contaminados. A regra desloca o alvo do atacante, mas não o elimina.
4. **Conhecimento posterior.** No caso real, sabemos hoje o que não se sabia em 27/07. A coleta na data de publicação reduz esse vazamento, mas não o elimina.
5. **Dados sintéticos.** A etapa 2 mede mecanismo, e não desempenho. Um modelo de linguagem real e um atacante adaptativo mudam os números, como já ressalva a [medição](MEDICAO-PORTAO.md).
6. **Limite do caso.** O único caso real documentado é de vulnerabilidades, e não de feed de CTI ([Dossiê 6](VIRADA.md)). A generalização para indicadores de rede ainda precisa ser demonstrada.

---

## 8. O que esta nota não afirma

- Não afirma que o sinal de rastro funciona. Afirma que ele não está coberto pelo limite provado em [6] e que vale testá-lo.
- Não afirma originalidade absoluta. A busca foi limitada (seção 1.4) e correções são bem-vindas.
- Não afirma nada sobre a autoria ou a motivação do caso de julho de 2026 ([ficha](CASO-SQLITE.md)).
- Não substitui o analista. A quarentena com rótulo existe para que a decisão final continue humana, como recomenda o modelo de copiloto [1].

---

## 9. Perguntas difíceis em aberto

1. **Fundamentação.** Se *p_r* precisa ser estimado empiricamente, o que impede a estimativa de herdar o mesmo viés dos sensores que ela pretende corrigir?
   *Resposta provisória:* nada impede por completo. A proposta é estimar *p_r* em infraestrutura de verdade-terreno conhecida (por exemplo, domínios próprios de teste) e declarar a cobertura por região.
2. **Método.** Comparar com a corroboração em dados sintéticos não favorece a regra nova, já que o pesquisador define o rastro?
   *Resposta provisória:* sim, e por isso a etapa 2 é uma análise de sensibilidade com *p_r* variando, enquanto a etapa 1 usa dado real.
3. **Validade.** Um único caso real basta para sustentar H2?
   *Resposta provisória:* não. Ele basta para uma demonstração de viabilidade. A generalização exige pelo menos um segundo caso, de preferência com indicadores de rede.

---

## 10. Próximos passos

- [ ] Montar o conjunto de controle da etapa 1 (registros legítimos dos mesmos produtos e meses).
- [ ] Estimar *p_r* para a linha "vulnerabilidade em software aberto" do catálogo.
- [ ] Estender `scripts/medir_portao.py` com o atributo de rastro (etapa 2).
- [ ] Registrar QP-A1 a QP-A3 em `data/agenda.json`.

Comentários e correções podem ser enviados como issue ou pull request, seguindo o [guia de contribuição](../CONTRIBUTING.md).

---

## Como citar

D. Lourenço, "O veneno que não deixa rastro: Detecção pela Ausência na admissão de CTI para assistentes de SOC," Nota de pesquisa nº 1, poisonAI, v0.1, dez. 2026. [Online]. Disponível: https://github.com/Ridd1kulusC0d3r/poisonAI/blob/main/docs/NOTA-01-AUSENCIA.md

---

## Referências

[1] E. A. Palmieri, M. C. Ghanem, D. Dunsin, Z. A. Baig, E. de Quincey e K.-K. R. Choo, "Agentic and Generative AI for Open-Source Intelligence and Cyber Investigations: Taxonomy, Evaluation, Challenges, and Future Directions," arXiv:2607.03233, 2026, doi: 10.48550/arXiv.2607.03233.

[2] W. Zou, R. Geng, B. Wang e J. Jia, "PoisonedRAG: Knowledge Corruption Attacks to Retrieval-Augmented Generation of Large Language Models," em *Proc. 34th USENIX Security Symposium*, 2025.

[3] D. Ceraku, "RAG-H: A RAG-Hardened SOC Framework for Trustworthy Threat Intelligence and AI Defence," em *Proc. European Conference on Cyber Warfare and Security (ECCWS)*, 2026, doi: 10.34190/eccws.25.1.4741.

[4] A. Jia, A. Ramesh, Z. Shamsi, D. Zhang e A. X. Liu, "AuthRank: Scoring Source Credibility to Counter Poisoning in CTI LLM Pipelines," arXiv:2510.20768v3, 2026. (Versões anteriores intituladas "RAGRank: Using PageRank to Counter Poisoning in CTI LLM Pipelines".)

[5] K. Patil, "RAGShield: Provenance-Verified Defense-in-Depth Against Knowledge Base Poisoning in Government Retrieval-Augmented Generation Systems," arXiv:2604.00387v1, 2026. (Versões posteriores foram retituladas; esta nota cita a v1.)

[6] P. K. Pathak e T. K. Sharma, "Coverage Is Not Containment: A Fundamental Limit of Admission-Time Defenses Against Coordinated Poisoning of Vector Retrieval," arXiv:2608.16044, 2026, doi: 10.48550/arXiv.2608.16044.

[7] V. G. Li, M. Dunn, P. Pearce, D. McCoy, G. M. Voelker, S. Savage e K. Levchenko, "Reading the Tea Leaves: A Comparative Analysis of Threat Intelligence," em *Proc. 28th USENIX Security Symposium*, 2019.

[8] P. Ranade, A. Piplai, S. Mittal, A. Joshi e T. Finin, "Generating Fake Cyber Threat Intelligence Using Transformer-Based Models," em *Proc. International Joint Conference on Neural Networks (IJCNN)*, 2021, doi: 10.1109/IJCNN52387.2021.9534192.

[9] T. Schaberreiter *et al.*, "A Quantitative Evaluation of Trust in the Quality of Cyber Threat Intelligence Sources," em *Proc. 14th International Conference on Availability, Reliability and Security (ARES)*, 2019, doi: 10.1145/3339252.3342112.

[10] D. B. Rubin, "Inference and Missing Data," *Biometrika*, vol. 63, n. 3, pp. 581–592, 1976, doi: 10.1093/biomet/63.3.581.

[11] D. I. MacKenzie, J. D. Nichols, G. B. Lachman, S. Droege, J. A. Royle e C. A. Langtimm, "Estimating Site Occupancy Rates When Detection Probabilities Are Less Than One," *Ecology*, vol. 83, n. 8, pp. 2248–2255, 2002, doi: 10.1890/0012-9658(2002)083[2248:ESORWD]2.0.CO;2.

[12] L. Bilge, E. Kirda, C. Kruegel e M. Balduzzi, "EXPOSURE: Finding Malicious Domains Using Passive DNS Analysis," em *Proc. Network and Distributed System Security Symposium (NDSS)*, 2011.

[13] B. Laurie, E. Messeri e R. Stradling, "Certificate Transparency Version 2.0," RFC 9162, dez. 2021, doi: 10.17487/RFC9162.

[14] R. J. Heuer Jr., *Psychology of Intelligence Analysis*. Washington, DC: Center for the Study of Intelligence, CIA, 1999.

[15] A. Berger, "SQLite Critical CVEs or LLM Slops," JFrog Security Research, 30 jul. 2026. [Online]. Disponível: https://research.jfrog.com/post/sqlite-critical-cves-or-llm-slops/

[16] R. Hipp, "Fake CVEs against SQLite," Fórum oficial do SQLite, 29 jul. 2026. [Online]. Disponível: https://sqlite.org/forum/forumpost/34bdf3b9bd759d4d

[17] M. AlSabah, M. Nabeel, Y. Boshmaf e E. Choo, "Content-Agnostic Detection of Phishing Domains using Certificate Transparency and Passive DNS," em *Proc. 25th International Symposium on Research in Attacks, Intrusions and Defenses (RAID)*, 2022, doi: 10.1145/3545948.3545958.

---

*Esta nota foi redigida com assistência de IA, seguindo o princípio 5 do [README](../README.md): confira no original antes de citar. As referências [1] a [4] e [6] a [17] foram conferidas no OpenAlex, no arXiv ou na bibliografia deste repositório em 10/12/2026. A referência [5] foi conferida pelo resumo da v1 indexado em busca, sem leitura do texto completo.*
