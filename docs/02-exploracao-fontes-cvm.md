# Exploração das fontes de dados da CVM

> Resultado da primeira análise dos dados, feita no notebook `notebooks/00_exploracao/01_explorar_fontes_cvm` (Sessão 5, dezembro de 2026). Serve de base para o desenho das camadas Bronze e Silver.

---

## 1. Como os dados são publicados

- **Portal:** Dados Abertos CVM, construído sobre o **CKAN**.
- **API:** `https://dados.cvm.gov.br/api/3/action/package_show?id=<conjunto>` devolve, em JSON, a lista de arquivos (*resources*) de cada conjunto, com nome, formato, URL e data de atualização.
- **Uso no projeto:** a ingestão descobre os arquivos pela API, em vez de usar endereços fixos (ingestão guiada por metadados).
- **Acesso a partir do Databricks:** confirmado a partir de um notebook em compute serverless.

| Conjunto (`id` na API) | Conteúdo |
|---|---|
| `fi-cad` | Cadastro de fundos, classes e subclasses (RCVM 175) e cadastro legado |
| `fi-doc-inf_diario` | Informe diário |
| `fi-doc-cda` | Composição das carteiras |
| `cia_aberta-cad` | Cadastro de companhias abertas |
| `cia_aberta-doc-fca` | Formulário cadastral das companhias |

Os cinco conjuntos somam **42 arquivos**, incluindo os **dicionários de dados** (pasta `META` no portal; os dados ficam na pasta `DADOS`).

## 2. Formato dos arquivos

| Característica | Valor |
|---|---|
| Empacotamento | ZIP (com um ou mais CSVs dentro); alguns dicionários em TXT |
| Separador | `;` (ponto e vírgula) |
| Cabeçalho | Sim |
| Encoding | **ISO-8859-1 (latin-1)** |

**O Spark não lê pacotes `.zip`** (lê `.gz` e `.bz2`, que comprimem um único arquivo). Por isso a coleta precisa de uma etapa de extração: o ZIP original fica guardado na landing, e os CSVs extraídos são lidos pelo Auto Loader. A extração é feita em blocos (`zipfile.open` + `shutil.copyfileobj`) para não carregar arquivos grandes na memória, com validação contra *zip slip*.

## 3. Volume observado

| Arquivo | Período | Linhas |
|---|---|---|
| Informe diário (`inf_diario_fi_202611`) | Novembro de 2026 | **486.777** |
| Cadastro de classes (`registro_classe.csv`) | Posição atual | **37.228** |

Estimativa do informe diário: cerca de **6 milhões de linhas por ano**.

## 4. Modelo de relacionamento

```
registro_fundo                    registro_classe                   registro_subclasse
──────────────────                ──────────────────                ──────────────────
ID_Registro_Fundo (PK) ──1:N──►   ID_Registro_Fundo (FK)
CNPJ_Fundo                        ID_Registro_Classe (PK) ──1:N──►  ID_Registro_Classe (FK)
CNPJ_Administrador                CNPJ_Classe                       ID_Subclasse (PK)
CPF_CNPJ_Gestor 🔒                Classificacao_Anbima
Diretor 🔒                        Patrimonio_Liquido
                                        ▲                                  ▲
                                        │ CNPJ padronizado                 │ ID_SUBCLASSE
                                        │                                  │
                              informe_diario (fato diário)
                              ───────────────────────────
                              Chave: CNPJ_FUNDO_CLASSE + ID_SUBCLASSE + DT_COMPTC
```

## 5. Descobertas

### 5.1 O CNPJ vem em formatos diferentes

| Arquivo | Campo | Tamanho | Formato |
|---|---|---|---|
| Informe diário | `CNPJ_FUNDO_CLASSE` | 18 (em 100% das linhas) | Com pontuação: `00.000.000/0000-00` |
| Cadastro de fundos | `CNPJ_Fundo` | 14 | Só dígitos |
| Cadastro de classes | `CNPJ_Classe` | 14 | Só dígitos |

Teste de join entre o informe (classes) e o cadastro de classes:

| Abordagem | CNPJs encontrados (de 25.520) |
|---|---|
| Sem padronizar | **0** (sem nenhum erro) |
| Com padronização (`regexp_replace(\D)` + `lpad(14, '0')`) | **25.274** (99%) |

**Regra para a Silver:** padronizar todo CNPJ (só dígitos, 14 posições, sempre `STRING`) antes de qualquer join.

### 5.2 `TP_FUNDO_CLASSE` define com qual cadastro o informe se liga

| Valor | Linhas (nov/2026) | Liga com |
|---|---|---|
| `CLASSES - FIF` | 486.432 | Cadastro de classes |
| `CLASSE FIF/FAPI` | 247 | A investigar (ver pendências) |
| `FI` | 98 | Cadastro de fundos (fundos não adaptados à RCVM 175) |

### 5.3 `ID_SUBCLASSE` é quase sempre nulo

**466.023 de 486.777 linhas (96%)** não têm subclasse: o informe é da classe inteira. Na chave composta do `MERGE`, a comparação precisa ser **segura para nulos** (`<=>`), porque `NULL = NULL` resulta em falso no SQL.

### 5.4 Tipos de dados (dicionário → Spark)

| Dicionário | Spark (Silver) | Exemplos |
|---|---|---|
| `numeric(p,s)` | `DECIMAL(p,s)` (nunca `FLOAT`/`DOUBLE` para dinheiro) | `VL_QUOTA` → `DECIMAL(27,12)`; `VL_PATRIM_LIQ` → `DECIMAL(17,2)` |
| `int` | `INT` | `NR_COTST` |
| `bigint` | `BIGINT` | `ID_Registro_Fundo`, `ID_Registro_Classe` |
| `date` | `DATE` | `DT_COMPTC` |
| `varchar`, `char` | `STRING` | Nomes, códigos |
| `varchar(1)` (S/N) | `BOOLEAN` | `Exclusivo`, `Classe_ESG` |
| CNPJ, CPF | `STRING` | Para não perder zeros à esquerda |

Na Bronze, todas as colunas ficam como texto; a conversão acontece na Silver.

Observações: o patrimônio líquido tem precisões diferentes entre arquivos (`numeric(24,2)` no cadastro e `numeric(17,2)` no informe), e os nomes de colunas seguem padrões diferentes (`VL_QUOTA` × `Patrimonio_Liquido`). Na Silver, todos os nomes passam a `snake_case` minúsculo.

### 5.5 Dados sensíveis

| Campo | Motivo |
|---|---|
| `CPF_CNPJ_Gestor` | É um CPF quando `Tipo_Pessoa_Gestor` indica pessoa física |
| `Diretor` | Nome de pessoa física |

Candidatos a *column masking* na fase de governança.

## 6. Lições de engenharia

Dois *bugs* silenciosos (código executado sem erro, com resultado errado) foram encontrados durante a exploração:

1. **Parser dos dicionários:** a expressão regular usava `\s*`, que também casa com quebra de linha, e capturava o texto da linha seguinte quando a descrição estava vazia. Correção: `[ \t]*`.
2. **Busca de arquivos:** a busca por trecho de texto (`registro_fundo_classe.zip`) também encontrava `meta_registro_fundo_classe.zip` e escolhia o primeiro. Correção: comparação pelo nome exato do arquivo, exigindo exatamente um resultado (*fail fast*).

Em ambos os casos, o problema só foi percebido porque a saída foi conferida.

## 7. Pendências

- Investigar os **246 CNPJs de classes sem correspondência** no cadastro (hipótese: classes `FIF/FAPI` em outro cadastro), usando `left_anti`.
- Testar a ligação dos registros `FI` com o cadastro de fundos.
- Explorar as composições de carteira (CDA), o cadastro de companhias abertas e o FCA.
