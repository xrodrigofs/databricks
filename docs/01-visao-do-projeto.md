# Fundos CVM Lakehouse — Visão do Projeto

> Plataforma de dados de fundos de investimento construída do zero no **Azure Databricks**, com dados públicos da **CVM** atualizados diariamente. Projeto de portfólio e de preparação para a certificação **Databricks Certified Data Engineer Associate**.

| | |
|---|---|
| **Status** | 🟡 Fase 0: Planejamento |
| **Início** | 13/12/2026 |
| **Duração prevista** | 12 semanas, cerca de 1 hora por dia |
| **Referência da certificação** | Guia oficial do exame, versão de 4 de maio de 2026 |

---

## 1. Contexto de negócio

Este projeto simula o trabalho de um time de dados de uma **plataforma de investimentos**, empresa que distribui fundos para clientes.

**O problema:** as áreas da empresa consultam dados de fundos em planilhas baixadas manualmente do site da CVM. Os números divergem entre as áreas, ninguém sabe qual versão é a correta, e dados sensíveis circulam sem controle.

**A solução:** um Lakehouse que coleta automaticamente os dados da CVM todos os dias, trata e valida as informações, guarda o histórico e entrega tabelas confiáveis a cada área, com controle de acesso.

### Áreas usuárias (stakeholders)

| Área | O que precisa | Exemplos de perguntas |
|---|---|---|
| **Produtos** | Escolher quais fundos oferecer aos clientes | Quais fundos mais captaram no mês? Qual a rentabilidade frente ao CDI? |
| **Risco** | Acompanhar concentração e exposição das carteiras | Quanto do patrimônio está nos 10 maiores ativos? Quais fundos têm mais crédito privado? |
| **Compliance** | Acompanhar mudanças cadastrais e acessar dados sensíveis | Quais fundos trocaram de gestor? Quais foram cancelados? |
| **BI** | Alimentar dashboards da diretoria | Captação líquida por gestora; evolução do patrimônio do mercado |

---

## 2. Glossário (para começar do zero)

| Termo | Significado |
|---|---|
| **Fundo de investimento** | "Condomínio" em que várias pessoas juntam dinheiro, gerido por profissionais |
| **Classe e subclasse** | Desde a Resolução CVM 175, um fundo pode ter várias classes (com carteiras próprias) e subclasses (com regras de cotas diferentes) |
| **Cota** | Fração do fundo. O valor da cota muda todo dia conforme os investimentos rendem |
| **Patrimônio Líquido (PL)** | Valor total do fundo, descontadas as obrigações |
| **Captação** | Dinheiro que entrou no fundo no dia (aplicações) |
| **Resgate** | Dinheiro que saiu do fundo no dia |
| **Captação líquida** | Captação menos resgate |
| **Gestora** | Empresa que decide onde investir o dinheiro do fundo |
| **Administradora** | Empresa responsável pela operação e pelas obrigações legais do fundo |
| **Carteira** | Lista de ativos que o fundo possui (ações, títulos públicos, debêntures…) |
| **CDI** | Taxa de referência usada para comparar a rentabilidade de fundos |
| **Companhia aberta** | Empresa com ações negociadas em bolsa, registrada na CVM |
| **CNPJ** | Identificador único de empresas e fundos; é a principal chave de relacionamento |

---

## 3. Fontes de dados

Todas são públicas e gratuitas. Os dados da CVM usam a licença **Open Data Commons Open Database License (ODbL)**.

| # | Conjunto | Arquivos | Atualização | Papel |
|---|---|---|---|---|
| 1 | Cadastro de fundos, classes e subclasses (RCVM 175) | 3 tabelas | Diária (terça a sábado, 08:00) | Dimensões |
| 2 | Cadastro de fundos não adaptados à RCVM 175 | 1 | Diária | Dimensão (legado) |
| 3 | Histórico de alterações cadastrais (ICVM 555) | vários, um por atributo | Diária | SCD Type 2 |
| 4 | Informe diário | 1 por mês | Diária (segunda a sábado, 08:00); mês atual e anterior recebem reapresentações | Fato principal |
| 5 | Composição das carteiras (CDA) | cerca de 12 por mês | Diária para M-1 a M-3; semanal para M-4 a M-12 | Fato de posições |
| 6 | Cadastro de companhias abertas | 1 | Diária | Dimensão de emissores |
| 7 | Formulário cadastral das companhias (FCA) | 9 | Semanal | Valores mobiliários (tickers), auditores |
| 8 | Banco Central — SGS (CDI, Selic, IPCA) | API REST | Diária | Benchmark |

> Os nomes exatos de arquivos e colunas serão confirmados na primeira aula prática, a partir dos dicionários de dados publicados pela CVM.

### Modelo de relacionamento (visão conceitual)

```mermaid
erDiagram
    GESTORA ||--o{ FUNDO : "gere"
    ADMINISTRADORA ||--o{ FUNDO : "administra"
    FUNDO ||--o{ CLASSE : "possui"
    CLASSE ||--o{ SUBCLASSE : "possui"
    FUNDO ||--o{ HISTORICO_CADASTRAL : "registra mudanças"
    CLASSE ||--o{ INFORME_DIARIO : "reporta todo dia"
    CLASSE ||--o{ POSICAO_CARTEIRA : "reporta todo mês"
    POSICAO_CARTEIRA }o--|| ATIVO : "contém"
    ATIVO }o--o| COMPANHIA_ABERTA : "é emitido por"
    COMPANHIA_ABERTA ||--o{ VALOR_MOBILIARIO : "negocia"
    CALENDARIO ||--o{ INFORME_DIARIO : "data"
    CALENDARIO ||--o{ INDICADOR_BCB : "data"
```

---

## 4. Arquitetura

```mermaid
flowchart LR
    subgraph Fontes
        CVM[Portal Dados Abertos CVM<br/>CSV em ZIP]
        BCB[API do Banco Central<br/>JSON]
    end

    subgraph Azure
        subgraph ADLS[ADLS Gen2]
            LAND[Landing<br/>arquivos originais]
        end
        subgraph DBX[Azure Databricks + Unity Catalog]
            BR[Bronze<br/>dados brutos em Delta]
            SI[Silver<br/>limpos, validados, com histórico]
            GO[Gold<br/>produtos de dados por área]
        end
    end

    CVM -->|Job diário: coleta| LAND
    BCB -->|Job diário: coleta| LAND
    LAND -->|Auto Loader / COPY INTO| BR
    BR -->|Declarative Pipelines<br/>qualidade + AUTO CDC| SI
    SI -->|views, materialized views| GO
    GO --> BI[Dashboards e SQL]
    GO --> SHARE[Delta Sharing<br/>parceiro externo]
```

### Camadas

| Camada | Conteúdo | Regras |
|---|---|---|
| **Landing** | Arquivos ZIP/CSV/JSON exatamente como baixados, organizados por data de coleta | Nunca alterar; é a prova do que foi recebido |
| **Bronze** | Dados brutos em Delta, com metadados de ingestão (arquivo de origem, data de carga) | Sem regras de negócio; schema evolution habilitada |
| **Silver** | Dados tipados, padronizados, deduplicados e validados; cadastro com histórico (SCD2) | Expectations de qualidade; MERGE idempotente |
| **Gold** | Tabelas e views para cada área | Nomes de negócio; acesso controlado por grupo |

### Padrões de nomenclatura (propostos)

| Objeto | Padrão | Exemplo |
|---|---|---|
| Catálogo (um por ambiente) | `fundos_<ambiente>` | `fundos_dev`, `fundos_prd` |
| Schema (um por camada) | nome da camada | `landing`, `bronze`, `silver`, `gold` |
| Tabela Bronze | `<fonte>_<conjunto>` | `bronze.cvm_inf_diario` |
| Tabela Silver | `<entidade>` | `silver.informe_diario`, `silver.fundo_hist` |
| Tabela Gold | `<assunto>_<grão>` | `gold.captacao_liquida_gestora_mensal` |
| Volume da landing | `landing.raw` | `/Volumes/fundos_dev/landing/raw/cvm/inf_diario/` |

---

## 5. Requisitos

### Funcionais
- Coletar os conjuntos da CVM e do Banco Central todos os dias, de forma automática.
- Reprocessar com segurança as reapresentações (o mesmo dia pode chegar corrigido depois).
- Manter o histórico de mudanças cadastrais dos fundos.
- Entregar tabelas Gold que respondam às perguntas das áreas.

### Não funcionais
| Requisito | Como será atendido |
|---|---|
| **Idempotência** | Reexecutar um job não duplica dados (MERGE e controle de arquivos processados) |
| **Qualidade** | Expectations na Silver; métricas de registros rejeitados |
| **Governança** | Unity Catalog; grupos por área; masking de CPF; row filters |
| **Observabilidade** | Histórico de execuções dos Jobs; logs; alertas de falha |
| **Custo** | Budget e alertas na Azure; compute que só existe durante o job; comparação entre job cluster e serverless |
| **Reprodutibilidade** | Todo o código e a configuração de jobs versionados no Git e implantados com Bundles |
| **Segurança** | Nenhuma credencial no código; segredos no Azure Key Vault |

### Fora do escopo (por enquanto)
- Dashboards elaborados (apenas os necessários para a prova e para validar a Gold).
- Machine learning.

---

## 6. Governança e segurança (planejamento)

| Grupo | Acesso |
|---|---|
| `grp_engenharia` | Todas as camadas em dev; deploy em prd somente via CI/CD |
| `grp_produtos` | Gold, com CPF mascarado |
| `grp_risco` | Gold e Silver de carteiras, com CPF mascarado |
| `grp_compliance` | Gold e Silver, incluindo CPF sem máscara |
| `grp_bi` | Somente views Gold |
| Service principal dos jobs | Executa os pipelines em produção |

Recursos a praticar: `GRANT`, `REVOKE`, `DENY`, column masking, row filters, tags e políticas ABAC, tabelas managed e external, Delta Sharing.

---

## 7. Decisões técnicas

| # | Decisão | Motivo |
|---|---|---|
| 1 | Dados de fundos de investimento da CVM | Públicos, atualizados diariamente, com mais de 20 arquivos relacionados por CNPJ e identificadores |
| 2 | Azure Databricks com Unity Catalog | Ambiente equivalente ao das empresas; governança exigida na prova |
| 3 | Um catálogo por ambiente e um schema por camada | Separação clara entre dev e prd; permissões simples por camada |
| 4 | Landing em Volume do Unity Catalog sobre ADLS Gen2 | Arquivos originais governados e auditáveis |
| 5 | Auto Loader para arquivos recorrentes; COPY INTO para cargas pontuais | Praticar e comparar os dois métodos cobrados na prova |
| 6 | AUTO CDC a partir de snapshots para o cadastro | O cadastro chega como "foto" completa diária; gera SCD2 automaticamente |
| 7 | **(revisada em 14/12/2026)** Serverless por padrão nos jobs do projeto; compute clássico (job cluster, all-purpose) apenas no workspace de laboratório, com comparação de custo e tempo | A prova recomenda serverless para jobs pequenos e frequentes; os tópicos de configuração de cluster e tuning do Spark exigem compute clássico |
| 8 | Declarative Automation Bundles + GitHub Actions | Padrão de CI/CD cobrado na prova e usado no mercado |
| 9 | Nenhum dado e nenhuma credencial no repositório | Boa prática de segurança e respeito à licença dos dados |
| 10 | **Workspace Serverless** como ambiente principal + **workspace Classic temporário** (laboratório) nas semanas de compute e performance, apagado depois do uso | O workspace Classic com Secure Cluster Connectivity cria um NAT Gateway com custo fixo de cerca de R$ 195/mês, mesmo sem uso. O Serverless não tem custo fixo de rede. Os dois compartilham o mesmo metastore regional, então enxergam os mesmos dados |
| 11 | Dados do projeto no **ADLS Gen2 próprio** (external location), e não no storage padrão do workspace Serverless | O compute clássico não acessa o storage padrão do Serverless; assim, o workspace de laboratório consegue ler os mesmos dados |
| 12 | Usuário administrador dedicado (`adm-databricks`) no Microsoft Entra ID, com verificação em duas etapas, usado só para administração | Contas pessoais da Microsoft falham no login do Account Console; separar a conta administrativa da conta do dia a dia é boa prática de segurança |
| 13 | Tags em todos os recursos Azure do projeto (`projeto`, `ambiente`, `responsavel`) | A assinatura é compartilhada; as tags permitem separar os custos por projeto e por pessoa no Cost Management |
| 14 | Coleta em duas etapas na landing: guardar o ZIP original e extrair os CSVs (em blocos, com validação contra *zip slip*) | O Spark não lê pacotes `.zip`; o original fica como prova do que foi recebido. Ver `docs/02-exploracao-fontes-cvm.md` |
| 15 | Na Silver, padronizar todo CNPJ (só dígitos, 14 posições, `STRING`) antes de joins; chave do informe diário com igualdade segura para nulos (`<=>`) | O informe usa CNPJ com pontuação e o cadastro sem; o join sem padronizar encontrou 0 de 25.520. `ID_SUBCLASSE` é nulo em 96% das linhas |
| 16 | Regra de ligação do informe diário: pelo CNPJ da classe; sem par, pelo CNPJ do fundo; registrar o nível da ligação | 273 classes reportam com o CNPJ do fundo; com a regra, 100% dos CNPJs do informe têm correspondência |

> Substitui o projeto anterior, "Mobilidade Rio", descartado em 13/12/2026 porque o cadastro GTFS não tinha atualização diária garantida.

---

## 8. Roadmap de 12 semanas

Domínios do exame: **1** Plataforma · **2** Ingestão · **3** Transformação · **4** Jobs · **5** CI/CD · **6** Troubleshooting/Otimização · **7** Governança.
⚠️ marca os pontos fracos identificados no simulado.

| Semana | Entregas no projeto | Domínios |
|---|---|---|
| 1 | Visão do projeto, VS Code, Python, Git, repositório no GitHub, primeiro commit | 5 |
| 2 | Azure (budget, storage, Access Connector), Unity Catalog, catálogos, schemas e volumes; tipos de compute ⚠️ | 1, 7 |
| 3 | Coleta dos arquivos da CVM e do Banco Central (REST) para a landing | 2 |
| 4 | Bronze com Auto Loader (schema evolution ⚠️) e COPY INTO | 2 |
| 5 | Silver: limpeza, tipos, joins, deduplicação ⚠️, MERGE idempotente | 3 |
| 6 | Declarative Pipelines: expectations, AUTO CDC/SCD2 ⚠️; Gold: views, materialized views, streaming tables | 3 |
| 7 | Lakeflow Jobs: DAG, retries, tasks condicionais, For Each, triggers por arquivo e por tabela | 4 |
| 8 | Git Folders, testes, Bundles com targets dev/prd, GitHub Actions | 5 |
| 9 | Spark UI, skew, shuffle, spill, Liquid Clustering ⚠️, predictive optimization, comparação de compute ⚠️ | 6, 1 |
| 10 | Governança completa: grupos, GRANT/REVOKE/DENY, masking, row filters, ABAC, Delta Sharing ⚠️ | 7 |
| 11 | Conclusão do projeto, documentação final, revisão dos pontos fracos | todos |
| 12 | Simulados cumulativos e avaliação de prontidão | todos |

---

## 9. Riscos

| Risco | Mitigação |
|---|---|
| Portal da CVM fora do ar ou com atraso | Retries no job; o processo seguinte não falha se não houver arquivo novo |
| Mudança de layout dos arquivos | Schema evolution no Auto Loader; colunas inesperadas registradas para análise |
| Custo acima do previsto na Azure | Budget com alertas; auto-termination; jobs sem cluster permanente |
| Reapresentações alterando dados já carregados | Chaves de negócio + MERGE; reprocessamento dos últimos meses |

---

## Fontes
- [CVM: Informe Diário](https://dados.cvm.gov.br/dataset/fi-doc-inf_diario)
- [CVM: Cadastro de Fundos](https://dados.cvm.gov.br/dataset/fi-cad)
- [CVM: Composição das Carteiras (CDA)](https://dados.cvm.gov.br/dataset/fi-doc-cda)
- [CVM: Cadastro de Companhias Abertas](https://dados.cvm.gov.br/dataset/cia_aberta-cad)
- [CVM: Formulário Cadastral (FCA)](https://dados.cvm.gov.br/dataset/cia_aberta-doc-fca)
