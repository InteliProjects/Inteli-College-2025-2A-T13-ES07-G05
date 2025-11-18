<Table>
  <tr>
    <td><a href= "https://www.comgas.com.br/"><img src="img/comgas.png" alt="Comgas" border="0"></td>
    <td>
      <a href= "https://www.inteli.edu.br/"><img src="img/logo-Inteli.png" alt="Inteli - Instituto de Tecnologia e Liderança" border="0"></a>
    </td>
  </tr>
</table>

# Nome do Projeto: Carbon

## Nome do Grupo: Carbon

## Integrantes:

- <a href="https://www.linkedin.com/in/anacdejesus/">Ana Carolina de Jesus Pacheco da Silva</a>
- <a href="https://www.linkedin.com/in/felipe-zillo-72b367247/">Felipe Gutierres Zillo</a>
- <a href="https://www.linkedin.com/in/fernandobertholdo/">Fernando Tavares Bertholdo</a>
- <a href="https://www.linkedin.com/in/henrique-botti-6272571a0/">Henrique Botti</a>
- <a href="https://www.linkedin.com/in/karine-victoria/">Karine Victoria Rosa da Paixão</a>
- <a href="https://www.linkedin.com/in/natalycunha /">Nataly de Souza Cunha</a>
- <a href="https://www.linkedin.com/in/tainacortez/">Tainá de Paiva Cortez</a>

# Sumário

- [1. Introdução](#1-introdução)
  - [1.1 Objetivo do Documento](#11-objetivo-do-documento)
- [2. Padrões de Codificação](#2-padrões-de-codificação)
  - [2.1 Naming Conventions](#21-naming-conventions)
  - [2.2 Formatação de Código](#22-formatação-de-código)
  - [2.3 Comentários e Documentação](#23-comentários-e-documentação)
- [3. Padrões de Projeto](#3-padrões-de-projeto)
  - [3.1 Design Patterns](#31-design-patterns)
  - [3.2 Arquitetura de Software](#32-arquitetura-de-software)
- [4. Práticas de Desenvolvimento](#4-práticas-de-desenvolvimento)
  - [4.1 Testes Automatizados](#41-testes-automatizados)
  - [4.2 Controle de Qualidade](#42-controle-de-qualidade)
- [5. Ferramentas e Tecnologias](#5-ferramentas-e-tecnologias)
  - [5.1 Ferramentas de Desenvolvimento](#51-ferramentas-de-desenvolvimento)
  - [5.2 Tecnologias e Frameworks](#52-tecnologias-e-frameworks)

# 1. Introdução

## 1.1 Objetivo do Documento

&emsp; Este documento apresenta os padrões de codificação e práticas de desenvolvimento para garantir a qualidade e a consistência do código. A adoção da padronização vai facilitar a manutenção futura, além de facilitar a legibilidade do código.

# 2. Padrões de Codificação

## 2.1 Naming Conventions

- Variáveis e Funções: Utilize camelCase
  - Exemplos:
    - ```let userName = "John";``` 
    - ```function calculateTotal() { ... } 

- Classes e Interfaces: Utilize PascalCase
  - Exemplos:
    - ```class UserProfile { ... }``` 
    - ```interface PaymentGateway { ... }```  

- Constantes: Utilize UPPER_CASE com underscores
  - Exemplo:
    - const MAX_USERS = 100; 

## 2.2 Formatação de Código

- Indentação: Utilize 2 espaços para indentação.
- Linhas: Mantenha o comprimento das linhas em até 80 caracteres.
- Chaves: Coloque chaves de abertura na mesma linha.
  - Exemplo:
    ```
    if (condition) {
        // código
    }
    ```

## 2.3 Comentários e Documentação

- Comentários de Linha: Use para explicar lógica complexa.
  - Exemplo: // Calcula o total com desconto

- Comentários de Bloco: Use para documentar funções e classes com JSDoc.
  - Exemplo: 
    ```
    /**
    * Calcula o total de um pedido.
    * @param {number} price - Preço do item.
    * @param {number} quantity - Quantidade do item.
    * @returns {number} Total calculado.
    */
    function calculateTotal(price, quantity) {
        return price * quantity;
    }
    ```

- Documentação da API
  - Utilizar SWAGGER para documentação da API a partir dos comentários do código.
  - Configure uma rota, como /docs, para que a documentação gerada pelo Swagger seja facilmente acessível aos desenvolvedores e stakeholders.

# 3. Padrões de Projeto

## 3.1 Design Patterns

&emsp; O Router Pattern foi adotado como padrão arquitetural principal para o sistema, funcionando como um orquestrador central que direciona requisições entre diferentes componentes e serviços. Este padrão atua como uma camada de abstração que desacopla os clientes dos serviços internos, proporcionando flexibilidade e escalabilidade.

## 3.2 Arquitetura de Software

&emsp; A arquitetura é baseada em serviços que operam de forma independente, cada um responsável por um domínio específico do negócio, comunicando-se através do router central para garantir escalabilidade e manutenibilidade.

# 4. Práticas de Desenvolvimento
## 4.1 Testes Automatizados

- Testes Unitários: Utilize Pytest para criar testes unitários
  - Exemplo:
    ```
    def test_adiciona():
            assert 1 + 2 == 3
    ```
    
## 4.2 Controle de Qualidade

- Revisão de Código: Todos os commits devem ser revisados por pelo menos um outro desenvolvedor.

- Sugestão: Utilizar Copilot para análise de código JavaScript/TypeScript.

# 5. Ferramentas e Tecnologias
## 5.1 Ferramentas de Desenvolvimento

- Editor de Código: Utilize Visual Studio Code como editor padrão.

## 5.2 Tecnologias e Frameworks

- Backend: Utilize Python.

- Frontend: Utilize React.js com JavaScript.
