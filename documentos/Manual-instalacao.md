<Table>
  <tr>
    <td><a href= "https://www.comgas.com.br/"><img src="img/comgas.png" alt="Comgas" border="0"></td>
    <td>
      <a href= "https://www.inteli.edu.br/"><img src="img/logo-Inteli.png" alt="Inteli - Instituto de Tecnologia e Liderança" border="0"></a>
    </td>
  </tr>
</table>

# Nome do Projeto: Fulgás -- Sistema de gerenciamento e automação de atendimentos ao cliente da Comgás

## Nome do Grupo: Carbon (G05)

## Manual de Instalação do Projeto

&emsp;Abaixo seguem instruções práticas para preparar e executar todo o sistema (backend, frontend e acesso ao banco de dados) em ambiente de desenvolvimento local.

### Requisitos mínimos
- Git instalado
- Python 3.10+ e pip
- Node.js 16+ e npm
- Cliente PostgreSQL (ex.: DBeaver, pgAdmin) opcional para inspeção do banco

### Estrutura relevante
- backend/ — código do servidor (FastAPI)
- frontend/ — aplicação React
- database/ — instruções e scripts relacionados ao PostgreSQL

### 1) Obter o código
1. Clone o repositório:
  - `git clone https://github.com/Inteli-College/2025-2A-T13-ES07-G05.git`
2. Entre na pasta do projeto:
  - `cd src`

### 2) Banco de dados (conexão para desenvolvimento/consulta)
Use seu cliente SQL preferido para conectar ao banco remoto de desenvolvimento com as credenciais fornecidas no diretório database. Valores importantes:
- HOST = dpg-d3imk73uibrs73d1qer0-a.oregon-postgres.render.com
- PORT = 5432
- USER = carbonuser
- PASSWORD = oJgofbyV763HysaOlWSdH18LMChbZwpR
- DATABASE = carbon_6e39

Estando conectado com o banco, você pode executar comandos SQL para a visualização das tabelas e dados:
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
    ```

### 3) Backend (FastAPI)
1. Vá para a pasta do backend:
  - cd src/backend
2. Instalar dependências:
  - pip install -r requirements.txt
3. Executar o comando para a execução do backend:
  - `uvicorn app.main:app --reload` ou `python -m uvicorn app.main:app --reload`
4. Interaja com as funcionalidades através do link `http://localhost:8000/docs`

### 4) Frontend (React)
1. Vá para a pasta do frontend:
  - cd src/frontend
2. Instale dependências:
  - npm install
3. Rode o servidor de desenvolvimento:
  - npm run dev
4. Interaja com a interface visual através do link `http://localhost:8080`