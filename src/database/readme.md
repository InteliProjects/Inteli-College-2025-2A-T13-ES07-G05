# Banco de dados (versão relacional) | PostgreSQL

&emsp;Este repositório também descreve o banco de dados relacional usado pela aplicação: o esquema entidade-relacionamento, tabelas, chaves primárias e estrangeiras, índices e scripts de migração. O banco armazena informações essenciais para a avaliação de atendimentos, como clientes, atendentes, registros de atendimento, avaliações, notas e comentários.

&emsp;Para se conectar ao banco localmente, siga os passos abaixo:

1. Através de uma **plataforma de gerenciamento de banco de dados** (ex: DBeaver), faça a conexão considerando as seguintes variáveis:
- HOST = dpg-d3imk73uibrs73d1qer0-a.oregon-postgres.render.com
- PORT = 5432
- USER = carbonuser
- PASSWORD = oJgofbyV763HysaOlWSdH18LMChbZwpR
- DATABASE = carbon_6e39

2. Execute comandos SQL para a visualização das tabelas e dados:
    ```sql
    -- Visualização de todos os dados da tabela chamadas
    SELECT * FROM chamadas; 

    -- Ver colunas de uma tabela (ex: chamadas)
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns
    WHERE table_name = 'chamadas'
    ORDER BY ordinal_position;

    -- Ver primeiras linhas de cada tabela
    SELECT * FROM chamadas LIMIT 20;
    SELECT * FROM clientes LIMIT 20;
    SELECT * FROM atendentes LIMIT 20;
    SELECT * FROM avaliacoes LIMIT 20;

    -- Contar registros para ter uma ideia do tamanho
    SELECT 'chamadas' AS tabela, COUNT(*) AS total FROM chamadas
    UNION ALL
    SELECT 'clientes', COUNT(*) FROM clientes
    UNION ALL
    SELECT 'atendentes', COUNT(*) FROM atendentes
    UNION ALL
    SELECT 'avaliacoes', COUNT(*) FROM avaliacoes;
    ```

    ```
