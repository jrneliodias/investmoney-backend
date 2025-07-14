# Documentação Técnica: investmoney-backend

Este documento centraliza o conhecimento técnico e os processos de negócio implementados na aplicação `investmoney-backend`.

## 1. Introdução e Visão Geral

### 1.1. Objetivo do Documento

O objetivo desta documentação é fornecer uma fonte de referência completa e detalhada sobre a arquitetura, processos de negócio, modelo de dados e fluxos de trabalho do sistema `investmoney-backend`. Ele se destina a desenvolvedores, analistas de negócio e outros stakeholders para facilitar a manutenção, o desenvolvimento de novas funcionalidades e o onboarding de novos membros na equipe.

### 1.2. Visão Geral do Sistema "investmoney-backend"

O `investmoney-backend` é o núcleo de uma plataforma financeira projetada para gerenciar operações de crédito. O sistema atua como um intermediário ou gestor de transações entre duas partes principais: Cedentes e Sacados.

- **Propósito de Negócio:** A plataforma parece facilitar a antecipação de credito para os Cedentes. Ela gerencia todo o ciclo de vida da operação: o cadastro e validação das partes, a análise de risco, a simulação e criação de contratos, e por fim, a gestão financeira das cobranças e pagamentos dos Sacados.

- **Principais Usuários:**
  - **Cedentes (`Assignors`):** Empresas ou Clínicas que utilizam a plataforma para cadastrar seus procedimentos, obter crédito e acompanhar sua carteira.
  - **Sacados (`Drawees`):** Os pacientes devedores das operações de crédito. Interagem com o sistema para, possivelmente, verificar seus débitos e realizar pagamentos.
  - **Administradores:** Equipe interna que opera a plataforma, gerencia os cadastros, aprova contratos, monitora as operações financeiras e utiliza dashboards analíticos.

### 1.3. Arquitetura da Aplicação

O sistema é construído como uma aplicação monolítica com uma forte organização modular, seguindo os padrões do framework Django. Ele expõe uma API RESTful para ser consumida por aplicações cliente.

- **Tecnologias Chave:**

  - **Backend:** Python 3, Django 5 e Django REST Framework.
  - **Banco de Dados:** PostgreSQL, confirmado pelo uso do driver `psycopg2`.
  - **Servidor WSGI:** Gunicorn.
  - **Autenticação:** A API é securizada utilizando JSON Web Tokens (JWT).
  - **Armazenamento de Arquivos:** Integração com um serviço de object storage compatível com S3 (como AWS S3), indicado pelas bibliotecas `boto3` e `django-storages`.
  - **Comunicação:** Utiliza SendGrid para o envio de e-mails transacionais e Twilio para notificações (SMS e Whatsapp).
  - **Análise de Dados:** Emprega bibliotecas como Pandas e Scikit-learn, sugerindo a existência de módulos para análise de risco e geração de relatórios.

- **Ambiente e Deploy:**
  - **Desenvolvimento:** O ambiente local é parcialmente containerizado com Docker, utilizando um contêiner para o banco de dados PostgreSQL.
  - **Produção:** A aplicação é implantada na plataforma Fly.io em contêineres Docker. O processo de deploy é automatizado, incluindo a aplicação de migrações do banco de dados. A infraestrutura é configurada para auto-scaling (incluindo scale-to-zero) para otimizar custos.

## 2. Estrutura do Código-Fonte

Esta seção detalha como o código-fonte está organizado, descrevendo a responsabilidade de cada módulo principal (Django App) e as convenções adotadas no projeto.

### 2.1. Organização dos Módulos (Django Apps)

A aplicação segue uma arquitetura modular, onde cada app encapsula uma área de negócio específica.

- `authentication`: Responsável pela gestão de usuários, autenticação via JWT, controle de papéis (roles) e permissões de acesso aos endpoints da API.

- `assignor`: Gerencia toda a lógica de negócio relacionada aos **Cedentes (Clínicas)**. Isso inclui o cadastro da clínica, seus dados bancários, e o registro dos procedimentos que ela oferece.

- `drawee`: Focado no **Sacado (Paciente)**. Gerencia o cadastro do paciente, dados pessoais, endereços, documentos, e o status do seu registro na plataforma.

- `contracts`: Centraliza a lógica de **contratos de crédito**. Este módulo lida com a criação de simulações de financiamento, a geração dos contratos formais e o gerenciamento do seu ciclo de vida (ex: status de aprovação).

- `billing`: Responsável por todo o ciclo financeiro. Ele gerencia a criação de cobranças (`Charges`), o controle de parcelas (`Installments`), a integração com serviços de pagamento e o acompanhamento do status dos pagamentos.

- `inquiries`: Orquestra as consultas a serviços externos para **análise de risco de crédito** dos pacientes. Ele armazena os resultados dessas análises para apoiar a decisão de aprovação do contrato.

- `file_manager`: Módulo transversal para o gerenciamento de arquivos. Controla o upload, armazenamento (via S3) e recuperação de documentos, como os documentos pessoais dos pacientes ou arquivos da clínica.

- `geolocalization`: Contém funcionalidades para calcular a distância entre endereços, provavelmente utilizado para encontrar clínicas próximas a um paciente ou para outras validações baseadas em localização.

- `dashboard`: Fornece os endpoints para a construção de painéis de controle. Agrega e sumariza dados de outros módulos (contratos, cobranças, cadastros) para apresentar uma visão geral do negócio.

- `messages`: Abstrai o envio de notificações. Utiliza serviços como SendGrid para e-mails e Twilio para SMS e WhatsApp, mantendo a comunicação com os usuários centralizada.

- `utils`: Contém código de utilidade geral, como constantes, helpers e paginação customizada, que são compartilhados por múltiplos apps.

### 2.2. Padrões e Convenções

- **Django Best Practices:** O código segue as convenções padrão do Django, separando lógica em `models`, `views`, `serializers`, e `urls` dentro de cada app.
- **Services Layer:** A presença de uma pasta `services` em vários apps (`assignor`, `billing`, `contracts`) demonstra a adoção de uma camada de serviço para encapsular regras de negócio complexas, mantendo os `views` mais limpos e focados no controle do fluxo HTTP.
- **Schemas:** O uso de uma pasta `schemas` (ex: em `billing` e `dashboard`) indica a provável utilização de schemas para validação de dados ou para a documentação da API (possivelmente com `drf-yasg`).
- **Filtros:** A pasta `filters` em apps como `assignor` e `billing` demonstra o uso do `django-filter` para fornecer filtragem avançada nos endpoints de listagem da API.
- **Testes:** Cada módulo possui uma pasta `tests`, indicando uma cultura de testes unitários e de integração para garantir a qualidade e a estabilidade do código.

## 4. Mapeamento de Processos de Negócio e Fluxos de Trabalho

Esta seção detalha os principais processos de negócio da aplicação, descrevendo o fluxo de dados, as regras de negócio e os componentes de software envolvidos em cada etapa.

### 4.1. Processo: Onboarding de Clínica (Cedente)

Este processo descreve o fluxo de cadastro de uma nova Clínica (Cedente) na plataforma. O objetivo é criar um registro para a clínica, um usuário associado com as permissões corretas, e registrar sua localização.

**Endpoint Principal:** `POST /api/public/assignors/` (View: `PublicAssignorCreateView`)

**Atores:**

- **Usuário Não Autenticado:** Um representante da clínica que realiza o cadastro inicial.

**Fluxo Detalhado:**

1.  **Requisição Inicial:** O sistema recebe uma requisição `POST` no endpoint público com os dados da clínica. O payload esperado (`AssignorDetailSerializer`) inclui:

    - Dados da Clínica: `fantasy_name`, `social_reason`, `cnpj`, `phone`, `email`.
    - Dados do Responsável: `responsible_name`, `responsible_email`, `responsible_phone`.
    - Dados de Acesso: `username`, `password` (para criar o novo usuário).
    - Objeto de Endereço: Um objeto aninhado `address` com os campos (`street`, `city`, `state`, `postal_code`, etc.).

2.  **Criação do Usuário (`UserService`):**

    - A view invoca o `UserService` para criar a identidade da clínica no sistema.
    - O serviço cria um novo objeto `User` com o `username`, `email` e `password` fornecidos.
    - **Regra de Negócio:** O novo usuário é automaticamente adicionado ao grupo de permissão `assignor`, garantindo que ele terá os privilégios corretos para operar como uma clínica.
    - **Validação:** O serviço impede que um usuário já associado a outra clínica seja usado novamente.

3.  **Geocodificação do Endereço (`GeocodingService`):**

    - A view extrai o objeto `address` da requisição.
    - O `GeocodingService` é chamado para converter o endereço textual em coordenadas geográficas (latitude e longitude).
    - **Ponto de Falha:** Se o serviço de geocodificação não conseguir resolver o endereço, a requisição é interrompida com um erro.

4.  **Criação da Clínica e Endereço (`AssignorDetailSerializer`):**

    - A lógica de criação é orquestrada pelo serializer, dentro de uma **transação atômica** de banco de dados para garantir consistência.
    - Ele verifica se já existe um `Address` com os mesmos dados. Se existir, ele é reutilizado; senão, um novo é criado.
    - O objeto `Assignor` é finalmente criado, associando o `User` (criado no passo 2) e o `Address`.

5.  **Criação da Geolocalização:**

    - Após a criação bem-sucedida da clínica, um registro `Geolocalization` é criado, armazenando a latitude e longitude obtidas no passo 3 e associando-as à nova clínica.

6.  **Resposta e Tratamento de Erros:**
    - **Sucesso:** Se todos os passos forem concluídos, o sistema retorna uma resposta `201 Created` com os dados da clínica recém-criada (excluindo a senha).
    - **Falha (Rollback):** O processo é projetado para ser resiliente. Se ocorrer qualquer erro durante os passos (ex: CNPJ duplicado, falha de validação, erro no serviço de geocodificação), a view captura a exceção e executa uma função de limpeza (`validation_error`) que **deleta todos os objetos criados** na tentativa (User, Assignor, Geolocalization). Isso impede que dados inconsistentes ou órfãos permaneçam no banco de dados.

### 4.2. Processo: Onboarding de Paciente (Sacado)

Este processo descreve o fluxo de cadastro de um novo Paciente (Sacado), que é iniciado por uma Clínica e finalizado pelo próprio paciente. É um fluxo em múltiplas etapas para garantir que o paciente seja validado e seus dados sejam coletados de forma completa.

**Atores:**

- **Clínica (Cedente):** Inicia o processo de pré-cadastro.
- **Paciente (Sacado):** Recebe as credenciais, acessa a plataforma e completa seu cadastro.

**Etapa 1: Pré-Cadastro pela Clínica**

**Endpoint Principal:** `POST /api/pre-registers/` (View: `PreRegisterView`)

1.  **Requisição:** Uma Clínica autenticada envia os dados básicos do Paciente, incluindo:
    - Dados do Paciente: `name`, `email`, `phone` e `cpf`.
    - Procedimentos: Uma lista de procedimentos que o paciente pretende financiar, cada um com `procedure` (ID) e `quantity`.
2.  **Criação do Pré-Cadastro:** Um registro `PreRegister` é criado, vinculando o Paciente à Clínica e aos procedimentos selecionados. Um link de cadastro único (`register_link`) é gerado e armazenado.
3.  **Criação do Usuário:** O sistema verifica se um `User` com o CPF do paciente já existe.
    - **Se não existe:** Um novo `User` é criado. O `username` é o CPF do paciente e a **senha inicial é definida como os 5 primeiros dígitos do CPF**. O usuário é adicionado ao grupo de permissões `drawee`.
    - **Se já existe:** O `User` existente é reutilizado.
4.  **Notificação ao Paciente (`MessageService`):** O sistema dispara um serviço para enviar as credenciais de acesso (usuário e senha provisória) ao Paciente, utilizando o número de telefone fornecido.

---

**Etapa 2: Cadastro Completo pelo Paciente**

Após receber suas credenciais, o paciente acessa a plataforma para completar seu cadastro. Este processo é dividido em dois passos principais.

**Endpoint Passo 1:** `POST /api/persons/` (View: `PersonCreateListView`)

1.  **Envio de Dados Pessoais:** O Paciente, agora autenticado com suas credenciais provisórias, submete um formulário com seus dados pessoais completos (endereço, data de nascimento, documentos, informações profissionais, etc.).
2.  **Criação do Objeto `Person`:** O sistema cria um registro `Person` com todas as informações detalhadas.
3.  **Verificação por SMS:** Após a criação da `Person`, o sistema envia um código de verificação para o celular do paciente para validar o número de telefone.

**Endpoint Passo 2:** `POST /api/drawees/` (View: `DraweeCreateListView`)

1.  **Requisição Final:** O front-end (após a criação bem-sucedida da `Person`) envia uma requisição final contendo o ID do objeto `Person` recém-criado e o ID do `Assignor` (a clínica que o indicou).
2.  **Criação do Objeto `Drawee`:** O sistema cria o registro `Drawee`, que é a entidade central do paciente. Este registro conecta as três peças fundamentais:
    - O `User` (para autenticação).
    - A `Person` (com os dados pessoais detalhados).
    - O `Assignor` (a clínica à qual ele está vinculado para esta operação).
3.  **Finalização do Ciclo:** O sistema localiza o `PreRegister` original (pelo CPF) e atualiza seu status para `registered`, indicando que o onboarding foi concluído com sucesso.

### 4.3. Processo: Simulação e Criação de Contrato

Este processo descreve o fluxo de como um financiamento é simulado, verificado e formalizado em um contrato.

**Atores:**

- **Paciente (Sacado)** ou **Clínica (Cedente):** Podem iniciar e conduzir o processo.

---

**Etapa 1: Simulação do Financiamento**

**Endpoint Principal:** `POST /api/drawee-simulations/` (View: `DraweeSimulationView`)

1.  **Requisição:** O usuário (paciente ou clínica) envia uma requisição com os parâmetros do financiamento desejado. O payload (`DraweeSimulationSerializer`) contém:
    - `drawee`: ID do Paciente.
    - `original_amount`: Valor base do procedimento.
    - `total_installment_amount`: Valor total a ser pago (com juros).
    - `downpayment`: Valor da entrada.
    - `installment_number`: Quantidade de parcelas.
    - `installment_value`: Valor de cada parcela.
    - `due_day`: O dia de vencimento mensal das parcelas.
2.  **Criação da Simulação:** O sistema valida os dados e cria um registro `DraweeSimulation`. Este objeto serve como um rascunho ou uma proposta das condições do financiamento, que pode ser revista antes da formalização.

---

**Etapa 2: Verificação de Identidade (Selfie)**

**Endpoint Principal:** `POST /api/drawee-selfie-contracts/upload/` (View: `DraweeSelfieContractUploadView`)

1.  **Requisição:** O paciente (ou a clínica em seu nome) faz o upload de um arquivo de imagem (selfie do paciente, ou foto do documento com a selfie). A requisição é do tipo `multipart/form-data` e contém:
    - `file`: O arquivo de imagem.
    - `drawee_id`: O ID do Paciente para associar o arquivo.
2.  **Upload para S3:** O arquivo não é salvo localmente. Ele é enviado diretamente para um bucket S3 da AWS (ou compatível), em um diretório específico para o paciente (`drawee_selfie_uploads/{drawee_id}/`).
3.  **Criação do Registro:** Um registro `DraweeSelfieContract` é criado no banco de dados, contendo a URL do arquivo no S3. Este registro serve como prova de identidade para a formalização do contrato.

---

**Etapa 3: Formalização do Contrato**

**Endpoint Principal:** `POST /api/contracts/` (View: `DraweeContractListCreateView`)

1.  **Requisição Final:** Com a simulação e a verificação de identidade prontas, uma requisição final é enviada para criar o contrato. O payload (`DraweeContractSerializer`) une todas as peças:
    - **IDs de Referência:** `drawee`, `assignor`, `drawee_simulation`, `drawee_selfie_contract`.
    - **Valores Financeiros:** Os mesmos campos da simulação são enviados novamente para confirmar os valores no contrato final.
    - **Status:** O contrato é criado com um status inicial (o padrão é `PENDING`), aguardando aprovação interna ou outras validações.
2.  **Criação do Contrato:** O sistema valida os IDs e os dados, e se tudo estiver correto, cria o objeto `DraweeContract`. Este é o registro formal do financiamento, que servirá de base para a geração das cobranças (`billing`).

### 4.4. Processo: Ciclo de Vida da Cobrança (Billing)

Este processo detalha como um contrato de financiamento aprovado é convertido em parcelas cobráveis e como essas cobranças são gerenciadas. A criação das cobranças não é automática; ela é iniciada por uma chamada de API, tipicamente por um administrador.

**Atores:**

- **Administrador:** Inicia o processo de geração de cobranças para um contrato.

**Endpoint Principal (Implícito):** Embora não haja uma view específica para orquestrar tudo, a lógica é encapsulada em `ChargeCreationService` e provavelmente exposta através de uma view genérica como `CreateChargeView`, que é acionada com parâmetros de parcelamento.

---

**Fluxo de Geração de Cobranças:**

O processo é orquestrado pelo `ChargeCreationService` e segue um padrão de projeto que delega responsabilidades específicas para outros serviços, garantindo um código limpo e desacoplado.

1.  **Requisição Inicial:** Um administrador envia uma requisição `POST` para o endpoint de criação de cobranças. O payload contém:

    - O `contract_id` a ser processado.
    - O `assignor_id` (Clínica) e `drawee_id` (Paciente).
    - Parâmetros do Financiamento: `valor_documento` (valor total a ser financiado), `numero_parcelas` e `data_vencimento` (da primeira parcela).

2.  **Orquestração (`ChargeCreationService`):**

    - Este é o serviço principal, que coordena todo o fluxo.
    - Ele valida os dados da requisição (ex: o número de parcelas deve ser maior que zero).
    - Ele chama o `InstallmentService` para obter a lógica de negócio do parcelamento.

3.  **Cálculo das Parcelas (`InstallmentService`):**

    - Este serviço é responsável por toda a lógica de parcelamento.
    - **Cálculo do Valor:** Ele calcula o valor de cada parcela (ex: `valor_documento` / `numero_parcelas`).
    - **Geração de Vencimentos:** Ele cria uma lista de datas de vencimento, começando com a data fornecida e incrementando um mês para cada parcela subsequente.

4.  **Criação em Loop e Registro Externo:**

    - O `ChargeCreationService` entra em um loop, iterando sobre a lista de datas de vencimento gerada pelo `InstallmentService`.
    - **Para cada parcela no loop:**
      a. Ele monta o payload (`charge_data`) específico para aquela parcela, com seu valor e data de vencimento.
      b. Ele invoca o `CobexpressService` para registrar a parcela individualmente.

5.  **Registro no Gateway de Pagamento (`CobexpressService`):**

    - Este serviço lida exclusivamente com a comunicação com o gateway de pagamento CobExpress.
    - Ele gera um token de autenticação JWT.
    - Ele envia os dados da parcela para a API do CobExpress.
    - Ele recebe a resposta do gateway, que contém dados cruciais como `linha_digitavel`, `codigo_barras` e o `id_boleto`.
    - Ele salva a cobrança no banco de dados como um objeto `CobexpressCharge`, incluindo a resposta do gateway.

6.  **Resultado Final:**
    - Ao final do processo, o `DraweeContract` foi totalmente desmembrado em uma série de registros `CobexpressCharge`.
    - Cada registro representa uma parcela do financiamento, com sua própria data de vencimento e com os dados necessários para o pagamento (linha digitável, código de barras) já armazenados. O sistema está pronto para que o paciente comece a pagar as parcelas.

### 4.5. Processo: Análise de Risco de Crédito

Este processo descreve como o sistema realiza a análise de risco de um paciente para apoiar a decisão de aprovação de um contrato de financiamento. O fluxo é manual, informativo e depende da ação de um administrador.

**Atores:**

- **Administrador:** Inicia a consulta de risco e, com base nela, aprova ou rejeita o contrato.

---

**Fluxo de Análise e Decisão:**

1.  **Criação do Contrato Pendente:** O processo começa após a criação de um `DraweeContract`, que entra no sistema com o status inicial de `PENDING`.

2.  **Consulta de Risco (Sob Demanda):**

    - **Endpoint:** `GET /api/inquiries/consultation/{cpf}/` (View: `InquiriesConsultationAPIView`)
    - **Gatilho:** Um administrador, para avaliar a viabilidade do contrato pendente, dispara manualmente uma consulta de risco, passando o CPF do paciente na URL.
    - **Serviço Externo:** A requisição ativa o `BigDataCorpInquiriesService`, que lida com a comunicação com o serviço de análise de crédito da BigDataCorp.

3.  **Integração com a BigDataCorp (`BigDataCorpInquiriesService`):**

    - **Autenticação:** O serviço se autentica na API externa utilizando um `AccessToken` e um `tokenId`.
    - **Requisição:** Ele envia uma requisição `POST` para a API da BigDataCorp, solicitando o dataset `partner_quod_credit_risk_details_person` para o CPF especificado.
    - **Resposta:** O serviço recebe um payload JSON detalhado contendo o perfil de crédito do paciente, incluindo dívidas, apontamentos negativos, histórico de consultas, etc.

4.  **Armazenamento e Apresentação:**

    - A `InquiriesConsultationAPIView` recebe a resposta.
    - **Armazenamento:** Ela cria um registro no modelo `Inquiries`, salvando o resultado bruto da consulta como um registro histórico para futuras auditorias.
    - **Apresentação:** A view processa os dados recebidos, enriquecendo-os com descrições amigáveis (de `HashMapFields`), e os retorna para o administrador que fez a chamada.

5.  **Decisão Manual de Aprovação/Rejeição:**
    - **Endpoint:** `PATCH /api/contracts/{id}/` (View: `DraweeContractUpdateView`)
    - **Ação:** Com base nas informações da análise de risco, o administrador toma uma decisão de negócio.
    - Ele então faz uma requisição `PATCH` para a view de atualização de contrato, enviando o `id` do contrato e o novo status no payload. Ex: `{"status": "approved"}` ou `{"status": "rejected"}`.
    - O contrato é atualizado no banco de dados, finalizando o processo de análise e decisão.

## 5. Documentação da API (Endpoints)

Esta seção fornece uma referência detalhada para cada endpoint da API do `investmoney-backend`, descrevendo como interagir com os recursos da aplicação.

### 5.0. Módulo: Autenticação

Endpoints responsáveis por gerenciar a autenticação e o ciclo de vida dos JSON Web Tokens (JWT), que são necessários para acessar a maioria dos recursos da API.

---

#### **Obter Token de Acesso (Login)**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/token/`
- **Permissões:** `AllowAny`
- **Descrição:** Este é o endpoint de login. O cliente envia as credenciais de usuário (`username` e `password`) e, se forem válidas, a API retorna um par de tokens: o `access` token (de curta duração, para ser usado em requisições subsequentes) e o `refresh` token (de longa duração, para obter novos `access` tokens sem precisar de novas credenciais).

##### **Corpo da Requisição (Request Body):**

| Campo      | Tipo     | Obrigatório | Descrição                       |
| :--------- | :------- | :---------- | :------------------------------ |
| `username` | `string` | Sim         | O nome de usuário para o login. |
| `password` | `string` | Sim         | A senha associada ao usuário.   |

##### **Exemplo de Requisição:**

```bash
curl -X POST https://sua-api.com/api/v1/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "clinic_user",
    "password": "somepassword"
  }'
```

##### **Respostas:**

- **`200 OK`** (Sucesso): Retorna os tokens de acesso e de atualização.
  ```json
  {
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
  ```
- **`401 Unauthorized`** (Credenciais Inválidas):
  ```json
  {
    "detail": "No active account found with the given credentials"
  }
  ```

---

#### **Atualizar Token de Acesso (Refresh)**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/token/refresh/`
- **Permissões:** `AllowAny`
- **Descrição:** Permite que um cliente obtenha um novo `access` token sem reenviar as credenciais, utilizando o `refresh` token válido obtido durante o login.

##### **Corpo da Requisição (Request Body):**

| Campo     | Tipo     | Obrigatório | Descrição                 |
| :-------- | :------- | :---------- | :------------------------ |
| `refresh` | `string` | Sim         | O `refresh` token válido. |

##### **Exemplo de Requisição:**

```bash
curl -X POST https://sua-api.com/api/v1/token/refresh/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

##### **Respostas:**

- **`200 OK`** (Sucesso): Retorna um novo `access` token.
  ```json
  {
    "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9... (novo token)"
  }
  ```
- **`401 Unauthorized`** (Token Inválido ou Expirado):
  ```json
  {
    "detail": "Token is invalid or expired",
    "code": "token_not_valid"
  }
  ```

---

#### **Verificar Token de Acesso**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/token/verify/`
- **Permissões:** `AllowAny`
- **Descrição:** Verifica se um `access` token fornecido é válido e não está expirado.

##### **Corpo da Requisição (Request Body):**

| Campo   | Tipo     | Obrigatório | Descrição                          |
| :------ | :------- | :---------- | :--------------------------------- |
| `token` | `string` | Sim         | O `access` token a ser verificado. |

##### **Exemplo de Requisição:**

```bash
curl -X POST https://sua-api.com/api/v1/token/verify/ \
  -H "Content-Type: application/json" \
  -d '{
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9... (access token)"
  }'
```

##### **Respostas:**

- **`200 OK`** (Sucesso): O token é válido. Retorna um corpo vazio.
  ```json
  {}
  ```
- **`401 Unauthorized`** (Token Inválido ou Expirado):
  ```json
  {
    "detail": "Token is invalid or expired",
    "code": "token_not_valid"
  }
  ```

---

#### **Invalidar Token de Acesso (Logout)**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/token/logout/`
- **Permissões:** `IsAuthenticated`
- **Descrição:** Realiza o "logout" do usuário, invalidando o `refresh` token para que ele não possa mais ser usado para obter novos `access` tokens. O `access` token em si continuará válido até expirar.

##### **Corpo da Requisição (Request Body):**

| Campo     | Tipo     | Obrigatório | Descrição                                                 |
| :-------- | :------- | :---------- | :-------------------------------------------------------- |
| `refresh` | `string` | Sim         | O `refresh` token a ser invalidado/colocado na blacklist. |

##### **Exemplo de Requisição:**

```bash
curl -X POST https://sua-api.com/api/v1/token/logout/ \
  -H "Content-Type: application/json" \
  -d '{
    "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }'
```

##### **Respostas:**

- **`200 OK`** (Sucesso): O token foi invalidado. Retorna um corpo vazio.
- **`400 Bad Request`** (Erro): Se o token fornecido for inválido.

---

### 5.1. Módulo: Cedente (Assignor)

Endpoints relacionados ao cadastro e gerenciamento de Clínicas (Cedentes), seus dados bancários, procedimentos e documentos.

---

### 5.1.1. Gestão de Cedentes (Clínicas)

#### **Cadastrar Nova Clínica (Público)**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/public/assignor/`
- **Permissões:** `AllowAny` (Aberto para qualquer usuário não autenticado).
- **Descrição:** Permite o cadastro de uma nova Clínica na plataforma. Cria o registro `Assignor`, um `User` associado (com o grupo de permissões `assignor`), `Address` e `Geolocalization`. O processo é transacional e reverte todas as criações em caso de falha.

##### **Corpo da Requisição (Request Body):**

O payload é definido pelo schema `AssignorDetail`.

| Campo                  | Tipo     | Obrigatório | Descrição                                           |
| ---------------------- | -------- | ----------- | --------------------------------------------------- |
| `fantasy_name`         | `string` | Sim         | Nome fantasia da clínica.                           |
| `social_reason`        | `string` | Sim         | Razão social da clínica.                            |
| `cnpj`                 | `string` | Sim         | CNPJ da clínica (deve ser único).                   |
| `phone`                | `string` | Sim         | Telefone principal de contato da clínica.           |
| `email`                | `string` | Sim         | E-mail principal da clínica (usado para o usuário). |
| `responsible_name`     | `string` | Sim         | Nome do responsável pela clínica.                   |
| `responsible_email`    | `string` | Sim         | E-mail do responsável.                              |
| `responsible_phone`    | `string` | Sim         | Telefone do responsável.                            |
| `username`             | `string` | Não         | Nome de usuário para o login da clínica.            |
| `password`             | `string` | Não         | Senha para o login da clínica.                      |
| `address`              | `object` | Sim         | Objeto contendo os dados de endereço.               |
| `address.street`       | `string` | Sim         | Rua do endereço.                                    |
| `address.number`       | `string` | Sim         | Número do endereço.                                 |
| `address.neighborhood` | `string` | Não         | Bairro do endereço.                                 |
| `address.city`         | `string` | Sim         | Cidade do endereço.                                 |
| `address.state`        | `string` | Sim         | Sigla do estado (UF).                               |
| `address.country`      | `string` | Sim         | País.                                               |
| `address.postal_code`  | `string` | Sim         | CEP do endereço.                                    |

##### **Respostas:**

- **`201 Created`** (Sucesso): Retorna o objeto `AssignorDetail` da clínica recém-criada.
- **`400 Bad Request`** (Erro de Validação): Ocorre se um campo obrigatório não for enviado ou se uma regra de negócio for violada.

---

#### **Listar e Criar Clínicas (Autenticado)**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/assignor/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:**
  - **`GET`:** Retorna uma lista paginada de clínicas. Um `Admin` pode ver todas, enquanto um `Assignor` vê apenas seu próprio registro.
  - **`POST`:** Permite que um usuário autenticado (como um admin) crie uma nova clínica.

##### **Parâmetros de Query (`GET`):**

| Parâmetro       | Tipo      | Descrição                                 |
| --------------- | --------- | ----------------------------------------- |
| `cnpj`          | `string`  | Filtra por CNPJ exato.                    |
| `fantasy_name`  | `string`  | Filtra por nome fantasia (busca parcial). |
| `social_reason` | `string`  | Filtra por razão social (busca parcial).  |
| `email`         | `string`  | Filtra por e-mail.                        |
| `phone`         | `string`  | Filtra por telefone.                      |
| `q`             | `string`  | Busca textual genérica nos campos.        |
| `page`          | `integer` | Número da página para paginação.          |
| `size`          | `integer` | Quantidade de resultados por página.      |

##### **Corpo da Requisição (`POST`):**

- Utiliza o mesmo schema `AssignorDetail` do endpoint público.

##### **Respostas:**

- **`200 OK`** (`GET`): Retorna um objeto de paginação com a lista de clínicas.
- **`201 Created`** (`POST`): Retorna o objeto `AssignorDetail` da clínica recém-criada.

---

#### **Obter, Atualizar e Deletar uma Clínica**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`
- **URL:** `/api/v1/assignor/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:**
  - **`GET`:** Retorna os detalhes completos de uma clínica específica.
  - **`PUT`:** Atualiza todos os campos de uma clínica.
  - **`PATCH`:** Atualiza parcialmente os dados de uma clínica.

##### **Parâmetros de URL:**

| Parâmetro | Tipo      | Descrição      |
| --------- | --------- | -------------- |
| `id`      | `integer` | ID da clínica. |

##### **Corpo da Requisição (`PUT`, `PATCH`):**

- Utiliza o schema `AssignorDetail` ou um subconjunto dele para o `PATCH`.

##### **Respostas:**

- **`200 OK`**: Retorna o objeto `AssignorDetail` completo e atualizado da clínica.
- **`404 Not Found`**: Se a clínica com o `id` especificado não existir.

---

### 5.1.2. Gestão de Dados Bancários

#### **Listar e Criar Dados Bancários**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/assignor/bank-data/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Gerencia os dados bancários associados a uma clínica.

##### **Corpo da Requisição (`POST`):**

| Campo            | Tipo      | Obrigatório | Descrição                |
| ---------------- | --------- | ----------- | ------------------------ |
| `assignor`       | `integer` | Sim         | ID da Clínica (Cedente). |
| `bank_name`      | `string`  | Sim         | Nome do banco.           |
| `agency_number`  | `string`  | Sim         | Número da agência.       |
| `account_number` | `string`  | Sim         | Número da conta.         |

##### **Respostas:**

- **`200 OK`** (`GET`): Retorna uma lista paginada dos dados bancários.
- **`201 Created`** (`POST`): Retorna o objeto de dados bancários recém-criado.

---

#### **Obter, Atualizar e Deletar Dados Bancários**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`, `DELETE`
- **URL:** `/api/v1/assignor/bank-data/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Ações de CRUD para um registro de dados bancários específico.

##### **Parâmetros de URL:**

| Parâmetro | Tipo      | Descrição                          |
| --------- | --------- | ---------------------------------- |
| `id`      | `integer` | ID do registro de dados bancários. |

##### **Respostas:**

- **`200 OK`**: (`GET`, `PUT`, `PATCH`): Retorna o objeto de dados bancários.
- **`204 No Content`** (`DELETE`): Indica que o registro foi deletado com sucesso.
- **`404 Not Found`**: Se o registro não for encontrado.

---

#### **Buscar Dados Bancários por CNPJ**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/assignor/bank-data/cnpj/{cnpj}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna uma lista de todas as contas bancárias associadas a uma Clínica (Cedente) específica, buscando pelo CNPJ da clínica.

##### **Parâmetros de URL:**

| Parâmetro | Tipo     | Descrição        |
| --------- | -------- | ---------------- |
| `cnpj`    | `string` | CNPJ da Clínica. |

##### **Respostas:**

- **`200 OK`**: Retorna uma lista de objetos de dados bancários. O schema de cada objeto é o mesmo do endpoint `POST /api/v1/assignor/bank-data/`.
- **`404 Not Found`**: Se a clínica com o `cnpj` especificado não existir.

---

### 5.1.3. Gestão de Procedimentos e Categorias

#### **Listar e Criar Categorias de Procedimento**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/assignor/procedure-category/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Gerencia as categorias nas quais os procedimentos podem ser agrupados.

##### **Parâmetros de Query (`GET`):**

| Parâmetro | Tipo     | Descrição                                      |
| --------- | -------- | ---------------------------------------------- |
| `name`    | `string` | Filtra pelo nome da categoria (busca parcial). |
| `q`       | `string` | Busca textual genérica no nome.                |

##### **Corpo da Requisição (`POST`):**

| Campo  | Tipo     | Obrigatório | Descrição               |
| ------ | -------- | ----------- | ----------------------- |
| `name` | `string` | Sim         | Nome da nova categoria. |

---

#### **Obter, Atualizar e Deletar Categoria de Procedimento**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`, `DELETE`
- **URL:** `/api/v1/assignor/procedure-category/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Ações de CRUD para uma categoria específica.

---

#### **Listar e Criar Procedimentos**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/assignor/procedure/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Gerencia os procedimentos oferecidos pelas clínicas.

##### **Parâmetros de Query (`GET`):**

| Parâmetro        | Tipo      | Descrição                                 |
| ---------------- | --------- | ----------------------------------------- |
| `name`           | `string`  | Filtra pelo nome do procedimento.         |
| `category_name`  | `string`  | Filtra pelo nome da categoria.            |
| `isActive`       | `boolean` | Filtra por procedimentos ativos/inativos. |
| `assignor__cnpj` | `string`  | Filtra pelo CNPJ da clínica.              |

##### **Corpo da Requisição (`POST`):**

| Campo         | Tipo      | Obrigatório | Descrição                                 |
| ------------- | --------- | ----------- | ----------------------------------------- |
| `name`        | `string`  | Sim         | Nome do procedimento.                     |
| `description` | `string`  | Sim         | Descrição detalhada do procedimento.      |
| `price`       | `number`  | Sim         | Preço do procedimento.                    |
| `category`    | `integer` | Sim         | ID da categoria do procedimento.          |
| `assignor`    | `integer` | Sim         | ID da clínica que oferece o procedimento. |
| `isActive`    | `boolean` | Não         | Define se o procedimento está ativo.      |

---

#### **Obter e Atualizar Procedimento**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`
- **URL:** `/api/v1/assignor/procedure/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Obtém ou atualiza um procedimento específico.

---

#### **Obter Resumo de Categorias de Procedimento**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/assignor/procedure-category/summary/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Retorna um resumo agregado das categorias de procedimento, incluindo a contagem de procedimentos por categoria e totais de procedimentos ativos e inativos. Útil para dashboards.

##### **Respostas:**

- **`200 OK`**: Retorna o objeto de resumo.
  ```json
  {
    "summary": [
      {
        "id": 1,
        "category": "Nome da Categoria 1",
        "procedure_count": 5
      },
      {
        "id": 2,
        "category": "Nome da Categoria 2",
        "procedure_count": 3
      }
    ],
    "total_procedures": 8,
    "total_active_procedures": 7,
    "total_inactive_procedures": 1
  }
  ```

### 5.1.4. Gestão de Documentos do Cedente

Endpoints para gerenciar os documentos enviados pelas Clínicas.

---

#### **Verificar Status de Documentos Enviados**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/assignor/uploaded-documents-status/{cnpj}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor`.
- **Descrição:** Retorna um resumo detalhado do status de todos os documentos enviados por uma clínica específica, agrupados por categoria. Este endpoint é ideal para construir painéis que monitoram o progresso do onboarding e da validação de documentos da clínica.

##### **Parâmetros de URL:**

| Parâmetro | Tipo     | Descrição        |
| --------- | -------- | ---------------- |
| `cnpj`    | `string` | CNPJ da Clínica. |

##### **Corpo da Resposta (Response Body):**

A resposta é um objeto onde cada chave representa uma categoria de documento. Para cada categoria, um objeto detalha a contagem de arquivos por status.

| Categoria           | Descrição                                                           |
| ------------------- | ------------------------------------------------------------------- |
| `PHOTO_DOCUMENTS`   | Documentos de identificação dos sócios (RG, CNH, Passaporte).       |
| `OPERATING_LICENSE` | Alvará de funcionamento.                                            |
| `REVENUE`           | Comprovantes de faturamento.                                        |
| `ADDRESS_PROOF`     | Comprovantes de endereço.                                           |
| `COUNCIL_CARD`      | Carteiras de conselho profissional (CRO, CRM).                      |
| `BANK_DETAILS`      | Comprovantes de dados bancários (extrato, comprovante de depósito). |

##### **Exemplo de Resposta:**

```json
{
  "PHOTO_DOCUMENTS": {
    "total": 2,
    "approved": 1,
    "pending": 0,
    "reproved": 1,
    "sent": 2,
    "review": 0,
    "is_completed": false
  },
  "OPERATING_LICENSE": {
    "total": 1,
    "approved": 1,
    "pending": 0,
    "reproved": 0,
    "sent": 1,
    "review": 0,
    "is_completed": true
  },
  "...": {}
}
```

### 5.2. Módulo: Sacado (Drawee)

Endpoints relacionados ao cadastro e gerenciamento de Pacientes (Sacados), cobrindo o fluxo de pré-cadastro, cadastro de dados pessoais e a criação da entidade final do Sacado.

---

### 5.2.1. Gestão do Pré-Cadastro

#### **Listar e Criar Pré-Cadastros**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/pre-register/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor | IsDrawee` (POST é normalmente iniciado pela Clínica).
- **Descrição:**
  - **`POST`**: Cria um registro de pré-cadastro para um novo paciente. Este é o primeiro passo do onboarding, que cria um `User` para o paciente (com senha provisória) e envia as credenciais para seu celular.
  - **`GET`**: Lista os pré-cadastros existentes, com suporte a filtros.

##### **Corpo da Requisição (`POST`):**

| Campo                  | Tipo      | Obrigatório | Descrição                                                                                |
| :--------------------- | :-------- | :---------- | :--------------------------------------------------------------------------------------- |
| `name`                 | `string`  | Sim         | Nome completo do paciente.                                                               |
| `email`                | `string`  | Sim         | E-mail do paciente.                                                                      |
| `phone`                | `string`  | Sim         | Celular do paciente (para envio das credenciais).                                        |
| `cpf`                  | `string`  | Sim         | CPF do paciente (deve ser único).                                                        |
| `assignor`             | `integer` | Não         | ID da Clínica (Assignor) que faz o pré-cadastro (geralmente inferido do usuário logado). |
| `procedures`           | `array`   | Sim         | Lista de objetos de procedimento.                                                        |
| `procedures.procedure` | `integer` | Sim         | ID do procedimento a ser financiado.                                                     |
| `procedures.quantity`  | `integer` | Sim         | Quantidade do procedimento.                                                              |

##### **Parâmetros de Query (`GET`):**

| Parâmetro | Tipo     | Descrição                                                |
| :-------- | :------- | :------------------------------------------------------- |
| `status`  | `string` | Filtra por status (`pending`, `registered`, `rejected`). |
| `cpf`     | `string` | Filtra por CPF exato.                                    |
| `name`    | `string` | Filtra por nome (busca parcial).                         |
| `cnpj`    | `string` | Filtra pelo CNPJ da clínica associada.                   |
| `q`       | `string` | Busca textual genérica.                                  |

##### **Respostas:**

- **`201 Created`** (`POST`): Retorna o objeto `PreRegisterDetails` completo.
- **`200 OK`** (`GET`): Retorna uma lista paginada de pré-cadastros.

---

#### **Obter e Atualizar Pré-Cadastro**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`
- **URL:** `/api/v1/pre-register/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor | IsDrawee`.
- **Descrição:** Permite obter os detalhes, atualizar completamente (`PUT`) ou parcialmente (`PATCH`) um registro de pré-cadastro existente.

---

#### **Obter Resumo de Status de Pré-Cadastros**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/pre-register/status-summary/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna um resumo com a contagem total de pré-cadastros para cada status.

##### **Respostas:**

- **`200 OK`**: Retorna o objeto de resumo.
  ```json
  {
    "pending": 10,
    "registered": 5,
    "rejected": 2,
    "total": 17
  }
  ```

---

### 5.2.2. Gestão dos Dados Pessoais (Person)

#### **Listar e Criar Dados Pessoais do Paciente**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/drawee/person/`
- **Permissões:** `IsAuthenticated` (Normalmente executado pelo Paciente/Drawee autenticado com credenciais provisórias).
- **Descrição:**
  - **`POST`**: Segundo passo do onboarding. O paciente envia seus dados pessoais detalhados, que criam o registro `Person` e tabelas associadas (`Address`, `PersonalDocument`). Após a criação, um código de verificação é enviado por SMS.
  - **`GET`**: Lista os registros de `Person` existentes.

##### **Corpo da Requisição (`POST`):**

_Nota: Este é um payload complexo com múltiplos objetos aninhados, definido pelo schema `Person`._

| Campo                | Tipo     | Obrigatório | Descrição                                                           |
| :------------------- | :------- | :---------- | :------------------------------------------------------------------ |
| `full_name`          | `string` | Sim         | Nome completo.                                                      |
| `birth_date`         | `string` | Sim         | Data de nascimento (`YYYY-MM-DD`).                                  |
| `nationality`        | `string` | Sim         | Nacionalidade.                                                      |
| `profession`         | `string` | Sim         | Profissão.                                                          |
| `income`             | `number` | Sim         | Renda mensal.                                                       |
| `marital_status`     | `string` | Sim         | Estado civil (`single`, `married`, `divorced`, `widower`, `widow`). |
| `mother_name`        | `string` | Sim         | Nome completo da mãe.                                               |
| `phone`              | `string` | Sim         | Celular principal.                                                  |
| `email`              | `string` | Sim         | E-mail principal.                                                   |
| `address`            | `object` | Sim         | Objeto de endereço residencial.                                     |
| `personal_documents` | `array`  | Sim         | Lista com os documentos pessoais (objetos `PersonalDocument`).      |
| `business`           | `object` | Não         | Objeto com informações de trabalho/empresa (`Business`).            |
| `spouse`             | `object` | Não         | Objeto com os dados do cônjuge (`Spouse`), se aplicável.            |

---

#### **Obter e Atualizar Dados Pessoais**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`
- **URL:** `/api/v1/drawee/person/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Ações de `GET`, `PUT` e `PATCH` para um registro de `Person` específico.

---

#### **Obter Dados Pessoais por CPF**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/drawee/person/cpf/{identification_number}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Busca e retorna um registro de `Person` diretamente pelo número do CPF.

---

#### **Obter Resumo do Status de Cadastro do Sacado**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/drawee/register-status/{user_cpf}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna um objeto detalhado com múltiplos indicadores booleanos que representam o progresso de um usuário (identificado pelo CPF) através do funil de cadastro. É um endpoint crucial para que a aplicação front-end possa guiar o usuário, mostrando quais etapas já foram concluídas e quais ainda estão pendentes.

##### **Parâmetros de URL:**

| Parâmetro  | Tipo     | Descrição                        |
| ---------- | -------- | -------------------------------- |
| `user_cpf` | `string` | CPF do usuário a ser consultado. |

##### **Corpo da Resposta (Response Body):**

A resposta é um objeto flat com uma série de flags de status. Abaixo alguns exemplos:

| Campo                       | Tipo      | Descrição                                                              |
| --------------------------- | --------- | ---------------------------------------------------------------------- |
| `is_pre_register_created`   | `boolean` | `true` se um registro de pré-cadastro existe para o CPF.               |
| `is_person_created`         | `boolean` | `true` se o registro `Person` com os dados detalhados foi criado.      |
| `is_phone_confirmed`        | `boolean` | `true` se o número de celular do usuário foi validado com código.      |
| `is_drawee_created`         | `boolean` | `true` se a entidade final `Drawee` foi criada.                        |
| `drawee_status`             | `string`  | O status atual do `Drawee` (`pending`, `accepted`, `rejected`).        |
| `is_all_documents_approved` | `boolean` | `true` se todos os documentos obrigatórios foram enviados e aprovados. |
| `is_front_rg_uploaded`      | `boolean` | `true` se a frente do RG foi enviada.                                  |
| `is_front_rg_approved`      | `boolean` | `true` se a frente do RG foi aprovada.                                 |
| `...`                       | `...`     | (outros status de documentos e selfies)                                |

### 5.2.3. Gestão de Sacados (Drawee)

#### **Listar e Criar Sacados**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/drawee/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor | IsDrawee`.
- **Descrição:**
  - **`POST`**: Terceiro e último passo do onboarding. Cria a entidade `Drawee` (Sacado), que une o `User`, a `Person` e o `Assignor`. Também atualiza o status do `PreRegister` original para `registered`.
  - **`GET`**: Retorna uma lista paginada de sacados, com filtros. Um `Admin` vê todos, um `Assignor` vê seus pacientes, e um `Drawee` vê a si mesmo.

##### **Corpo da Requisição (`POST`):**

| Campo      | Tipo      | Obrigatório | Descrição                                                                   |
| :--------- | :-------- | :---------- | :-------------------------------------------------------------------------- |
| `person`   | `integer` | Sim         | ID do objeto `Person` criado no passo anterior.                             |
| `assignor` | `integer` | Sim         | ID da Clínica (Assignor) à qual o paciente está se vinculando.              |
| `user`     | `integer` | Não         | ID do `User`. Geralmente inferido pelo sistema a partir do CPF na `Person`. |

##### **Parâmetros de Query (`GET`):**

| Parâmetro               | Tipo     | Descrição                                            |
| :---------------------- | :------- | :--------------------------------------------------- |
| `name`                  | `string` | Filtra por nome do paciente (busca parcial).         |
| `identification_number` | `string` | Filtra pelo número de um documento de identificação. |
| `assignor__cnpj`        | `string` | Filtra pelo CNPJ da clínica associada.               |
| `search`                | `string` | Busca genérica pelo nome ou CPF do paciente.         |

---

#### **Obter e Atualizar Detalhes de um Sacado**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`
- **URL:** `/api/v1/drawee/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor | IsDrawee`.
- **Descrição:**
  - **`GET`**: Retorna os detalhes completos de um único sacado.
  - **`PUT` / `PATCH`**: Permite a atualização completa ou parcial de um sacado. O caso de uso principal é a atualização do `status` (`pending`, `accepted`, `rejected`).

### 5.2.4. Gestão de Empresas (Enterprise)

Endpoints para gerenciar as empresas onde os sacados podem trabalhar.

---

#### **Listar Empresas**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/drawee/enterprises/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna uma lista paginada de todas as empresas cadastradas no sistema.

##### **Respostas:**

- **`200 OK`**: Retorna uma lista paginada de objetos `Enterprise`.

### 5.3. Módulo: Contratos (Contracts)

Endpoints para simular, criar e gerenciar contratos de financiamento. O fluxo é dividido em três etapas principais: a simulação das condições, a verificação de identidade com uma selfie, e a formalização do contrato.

---

### 5.3.1. Gestão de Simulações de Financiamento (`DraweeSimulation`)

#### **Listar e Criar Simulações**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/contract/drawee-simulations/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:**
  - **`POST`**: Cria um registro de `DraweeSimulation`, que serve como um rascunho para as condições de um financiamento.
  - **`GET`**: Lista todas as simulações paginadas.

##### **Corpo da Requisição (`POST`):**

| Campo                      | Tipo      | Obrigatório | Descrição                                           |
| :------------------------- | :-------- | :---------- | :-------------------------------------------------- |
| `drawee`                   | `integer` | Sim         | ID do Paciente (Sacado) para quem é a simulação.    |
| `original_amount`          | `number`  | Sim         | Valor original do financiamento, sem juros.         |
| `total_installment_amount` | `number`  | Sim         | Valor total a ser pago, incluindo juros.            |
| `downpayment`              | `number`  | Sim         | Valor da entrada a ser paga pelo paciente.          |
| `installment_number`       | `integer` | Sim         | Número total de parcelas.                           |
| `installment_value`        | `number`  | Sim         | Valor de cada parcela mensal.                       |
| `due_day`                  | `integer` | Sim         | Dia do mês para o vencimento das parcelas (ex: 10). |

---

#### **Obter Simulações por Sacado**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/contract/drawee-simulations/drawee/{drawee_id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna uma lista paginada de todas as simulações associadas a um `drawee_id` específico.

---

#### **Deletar uma Simulação**

- **Verbo HTTP:** `DELETE`
- **URL:** `/api/v1/contract/drawee-simulations/delete/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Remove um registro de simulação do sistema.

##### **Respostas:**

- **`204 No Content`**: Indica que a simulação foi deletada com sucesso.
- **`404 Not Found`**: Se a simulação não for encontrada.

---

#### **Listar Simulações Disponíveis por CPF**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/contract/simulations-available/cpf/{cpf}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Busca e retorna uma lista de simulações de financiamento que estão disponíveis para um determinado CPF.

---

#### **Enviar Detalhes de Simulação**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/contract/simulations/send-installments/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Endpoint provavelmente utilizado para reenviar os detalhes de uma simulação (possivelmente por e-mail ou SMS) para o cliente. O corpo da requisição é o próprio objeto de simulação.

---

### 5.3.2. Gestão de Verificação de Identidade (Selfie)

#### **Fazer Upload de Selfie para Contrato**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/contract/drawee-contract-selfie/upload/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Faz o upload de um arquivo de imagem (selfie) para verificação de identidade. O arquivo é enviado para um bucket S3, e um registro `DraweeSelfieContract` é criado no banco de dados.

##### **Corpo da Requisição (Form-Data):**

A requisição deve ser do tipo `multipart/form-data` e incluir o arquivo da imagem.

| Campo    | Tipo      | Obrigatório | Descrição                                    |
| :------- | :-------- | :---------- | :------------------------------------------- |
| `file`   | `file`    | Sim         | O arquivo de imagem (selfie).                |
| `drawee` | `integer` | Não         | ID do Paciente (Sacado) associado.           |
| `type`   | `string`  | Sim         | Tipo do arquivo (ex: "SELFIE", "DOCUMENTO"). |

---

#### **Listar e Atualizar Selfies**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`, `DELETE`
- **URLs:**
  - Listar: `/api/v1/contract/drawee-contract-selfie/list/`
  - Atualizar: `/api/v1/contract/drawee-contract-selfie/upload/{id}/`
  - Deletar: `/api/v1/contract/drawee-contract-selfie/delete/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:**
  - **`GET`**: Lista todos os registros de selfie.
  - **`PUT`/`PATCH`**: Atualiza um registro de selfie existente.
  - **`DELETE`**: Deleta um registro de selfie.

---

#### **Download da Selfie do Contrato**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/contract/drawee-contract-selfie/download/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Fornece um meio para baixar o arquivo de imagem (selfie) associado a um registro de verificação de identidade. A resposta provavelmente será o próprio arquivo ou um redirecionamento para uma URL assinada do S3.

---

### 5.3.3. Gestão de Contratos (`DraweeContract`)

#### **Listar e Criar Contratos**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/contract/drawee-contract/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:**
  - **`POST`**: Etapa final que cria o `DraweeContract` formal, unindo a simulação e a selfie.
  - **`GET`**: Lista todos os contratos, com filtros.

##### **Corpo da Requisição (`POST`):**

| Campo                    | Tipo      | Obrigatório | Descrição                                                                             |
| :----------------------- | :-------- | :---------- | :------------------------------------------------------------------------------------ |
| `drawee`                 | `integer` | Sim         | ID do Paciente (Sacado).                                                              |
| `assignor`               | `integer` | Sim         | ID da Clínica (Cedente).                                                              |
| `drawee_simulation`      | `integer` | Sim         | ID da Simulação criada anteriormente.                                                 |
| `drawee_selfie_contract` | `integer` | Sim         | ID do registro da Selfie criada anteriormente.                                        |
| `total_amount`           | `number`  | Sim         | Valor total do contrato.                                                              |
| `downpayment`            | `number`  | Sim         | Valor da entrada.                                                                     |
| `installment_number`     | `integer` | Sim         | Número de parcelas.                                                                   |
| `installment_value`      | `number`  | Sim         | Valor da parcela.                                                                     |
| `due_day`                | `integer` | Sim         | Dia do vencimento.                                                                    |
| `status`                 | `string`  | Não         | Status inicial. Padrão: `PENDING`. Enum: `PENDING`, `APPROVED`, `REPROVED`, `REVIEW`. |

##### **Parâmetros de Query (`GET`):**

| Parâmetro  | Tipo     | Descrição                      |
| :--------- | :------- | :----------------------------- |
| `status`   | `string` | Filtra por status do contrato. |
| `assignor` | `string` | Filtra pelo ID do cedente.     |

---

#### **Obter Detalhes de um Contrato**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/contract/drawee-contract/contract/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna os detalhes completos de um único contrato, incluindo dados do sacado, cedente e parcelas, se houver.

---

#### **Listar Contratos por Sacado**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/contract/drawee-contract/drawee/{drawee_id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna uma lista paginada de todos os contratos associados a um `drawee_id` (ID do Sacado) específico.

##### **Parâmetros de URL:**

| Parâmetro   | Tipo      | Descrição     |
| ----------- | --------- | ------------- |
| `drawee_id` | `integer` | ID do Sacado. |

##### **Respostas:**

- **`200 OK`**: Retorna uma lista paginada de objetos `DraweeContractDetail`.
- **`404 Not Found`**: Se o sacado não for encontrado.

---

#### **Atualizar e Deletar um Contrato**

- **Verbos HTTP:** `PATCH`, `DELETE`
- **URLs:**
  - Atualizar: `/api/v1/contract/drawee-contract/update/{id}/`
  - Deletar: `/api/v1/contract/drawee-contract/delete/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:**
  - **`PATCH`**: Permite a atualização parcial de um contrato. O principal caso de uso é a atualização do `status` por um administrador.
  - **`DELETE`**: Remove um contrato do sistema.

### 5.4. Módulo: Cobrança (Billing)

Endpoints para gerar e gerenciar cobranças e parcelas de um contrato.

---

#### **Criar Cobrança Única (Manual)**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/billing/cobexpress/create-charge-manually/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Endpoint utilizado para criar uma nova cobrança (boleto) no gateway de pagamento CobExpress. Este endpoint é normalmente usado para gerar cobranças avulsas ou para iniciar o faturamento de uma entrada.

##### **Corpo da Requisição (Request Body):**

| Campo                       | Tipo      | Obrigatório | Descrição                                                        |
| :-------------------------- | :-------- | :---------- | :--------------------------------------------------------------- |
| `drawee_id`                 | `integer` | Sim         | ID do Sacado (Paciente).                                         |
| `ocorrencia_remessa`        | `string`  | Sim         | Código da ocorrência. Ex: "1" para Registro de Título.           |
| `numero_documento`          | `string`  | Sim         | Número do documento (ex: número da nota fiscal).                 |
| `data_emissao`              | `string`  | Sim         | Data de emissão do título (`YYYY-MM-DD`).                        |
| `data_vencimento`           | `string`  | Sim         | Data de vencimento do título (`YYYY-MM-DD`).                     |
| `valor_documento`           | `number`  | Sim         | Valor nominal do título.                                         |
| `especie_documento`         | `string`  | Sim         | Código da espécie do título. Ex: "04" para Duplicata de Serviço. |
| `tipo_protesto_negativacao` | `string`  | Sim         | Código para protesto (`0`, `1`, ou `2`).                         |
| `codigo_pagador`            | `string`  | Sim         | Código de identificação do pagador no sistema.                   |
| `tipo_inscricao_pagador`    | `string`  | Sim         | "1" para CPF, "2" para CNPJ.                                     |
| `inscricao_pagador`         | `string`  | Sim         | CPF ou CNPJ do pagador.                                          |
| `nome_pagador`              | `string`  | Sim         | Nome completo ou razão social do pagador.                        |
| `logradouro_pagador`        | `string`  | Sim         | Endereço do pagador.                                             |
| `numero_logradouro_pagador` | `string`  | Sim         | Número do endereço do pagador.                                   |
| `cep_pagador`               | `string`  | Sim         | CEP do pagador (formato `dddddddd`).                             |
| `bairro_pagador`            | `string`  | Sim         | Bairro do pagador.                                               |
| `municipio_pagador`         | `string`  | Sim         | Cidade do pagador.                                               |
| `uf_pagador`                | `string`  | Sim         | UF do pagador.                                                   |
| `nosso_numero`              | `string`  | Não         | Identificador da cobrança no sistema do cedente.                 |
| `percentual_juros`          | `number`  | Não         | Percentual mensal de juros.                                      |
| `percentual_multa`          | `number`  | Não         | Percentual de multa por atraso.                                  |

##### **Respostas:**

- **`200 OK`** (Sucesso): Retorna o objeto completo da cobrança (`CobexpressCharge`) criada.
- **`400 Bad Request`** (Erro de Validação): Se algum campo obrigatório estiver faltando ou for inválido.
- **`404 Not Found`**: Se o `drawee_id` não for encontrado.

---

#### **Criar Parcelas para um Contrato**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/billing/cobexpress/create-installment-charge/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Este é o principal endpoint para o faturamento de um contrato. Ele orquestra a criação de **todas as parcelas** de uma só vez. O serviço por trás dele (`ChargeCreationService`) calcula os vencimentos e valores e, em seguida, registra cada parcela individualmente no gateway CobExpress.

##### **Corpo da Requisição (Request Body):**

O corpo da requisição é um objeto `CobexpressCharge` simplificado, contendo as informações mestras do contrato a ser faturado.

| Campo             | Tipo      | Obrigatório | Descrição                                   |
| :---------------- | :-------- | :---------- | :------------------------------------------ |
| `contract`        | `integer` | Sim         | ID do Contrato a ser faturado.              |
| `assignor`        | `integer` | Sim         | ID da Clínica (Cedente).                    |
| `drawee`          | `integer` | Sim         | ID do Paciente (Sacado).                    |
| `valor_documento` | `number`  | Sim         | Valor total a ser parcelado.                |
| `numero_parcelas` | `integer` | Sim         | Número de parcelas.                         |
| `data_vencimento` | `string`  | Sim         | Data de vencimento da **primeira** parcela. |

##### **Respostas:**

- **`200 OK`**: Retorna uma **lista** de objetos `CobexpressCharge`, um para cada parcela criada.
- **`400 Bad Request`**: Se os dados do contrato forem inválidos.
- **`404 Not Found`**: Se o contrato, cedente ou sacado não forem encontrados.

---

#### **Obter Resumo de Status das Cobranças**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/billing/cobexpress/summary/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna um resumo com a contagem total de cobranças (parcelas) para cada status possível no sistema.

##### **Respostas:**

- **`200 OK`**: Retorna um objeto com a contagem para cada status.
  ```json
  {
    "PENDING": 50,
    "PAID": 120,
    "CANCELED": 5,
    "BLOCKED": 2,
    "DOWNLOADED": 15,
    "total": 192
  }
  ```

---

#### **Listar Cobranças (Parcelas)**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/billing/cobexpress/installment-charges/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor | IsDrawee`.
- **Descrição:** Retorna uma lista paginada de todas as cobranças individuais. A visibilidade depende do perfil do usuário.

##### **Parâmetros de Query (Query-string):**

| Parâmetro          | Tipo      | Descrição                                                |
| :----------------- | :-------- | :------------------------------------------------------- |
| `status`           | `string`  | Filtra por status da cobrança (`PENDING`, `PAID`, etc.). |
| `data_vencimento`  | `string`  | Filtra por data de vencimento exata.                     |
| `valor_documento`  | `number`  | Filtra por valor exato.                                  |
| `numero_documento` | `string`  | Filtra pelo número do documento.                         |
| `sequencial`       | `integer` | Filtra pelo número sequencial da parcela no contrato.    |
| `assignor__cnpj`   | `string`  | Filtra pelo CNPJ da clínica.                             |

---

#### **Obter Detalhes de uma Cobrança**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/billing/cobexpress/installment-charge/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin | IsAssignor | IsDrawee`.
- **Descrição:** Retorna os detalhes completos de uma única cobrança (parcela), especificada pelo seu `id`.

---

#### **Listar Cobranças por Contrato ou Sacado**

- **Verbos HTTP:** `GET`
- **URLs:**
  - Por Contrato: `/api/v1/billing/cobexpress/installment-charge/contract/{contract_id}/`
  - Por Sacado: `/api/v1/billing/cobexpress/installment-charge/drawee/{drawee_id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Variações do endpoint de listagem que filtram diretamente as cobranças por um `contract_id` ou `drawee_id` específico. Suportam os mesmos parâmetros de query da listagem geral.

---

### 5.4.1. Utilitários CobExpress

#### **Gerar Token de Autenticação**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/billing/cobexpress/generate-token/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Endpoint utilitário para gerar um token JWT de autenticação para interagir diretamente com a API do CobExpress, usando as chaves de acesso fornecidas.

##### **Corpo da Requisição (Request Body):**

| Campo                | Tipo     | Obrigatório | Descrição                               |
| :------------------- | :------- | :---------- | :-------------------------------------- |
| `account_access_key` | `string` | Sim         | Chave de acesso da conta no CobExpress. |
| `general_access_key` | `string` | Sim         | Chave de acesso geral no CobExpress.    |

##### **Respostas:**

- **`200 OK`**: Retorna o token JWT.
  ```json
  {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
  ```

### 5.5. Módulo: Consultas e Análise de Risco (Inquiries)

Endpoints para realizar consultas de análise de risco de crédito, tanto em serviços externos quanto utilizando um modelo de risco interno.

---

### 5.5.1. Consulta de Crédito Externo (BigDataCorp)

Endpoints para interagir com o provedor de dados de crédito BigDataCorp.

#### **Realizar Nova Consulta de Crédito por CPF**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/inquiries/big-data-corp/make-inquiry/{cpf}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Realiza uma consulta sob demanda no serviço da BigDataCorp para obter o perfil de crédito de um paciente. O resultado completo da consulta é salvo no banco de dados para fins de histórico e uma versão formatada e enriquecida é retornada ao administrador.

##### **Parâmetros de URL:**

| Parâmetro | Tipo     | Obrigatório | Descrição               |
| --------- | -------- | ----------- | ----------------------- |
| `cpf`     | `string` | Sim         | O CPF a ser consultado. |

##### **Exemplo de Resposta (Sucesso):**

- **`200 OK`**: Retorna uma lista de objetos, onde cada objeto contém um campo do resultado da consulta e sua descrição.
  ```json
  [
    {
      "match_keys": "{11122233344}",
      "description": "Chaves de busca utilizadas"
    },
    {
      "total_indebtedness_value": 5430.5,
      "description": "Valor total de dívidas em aberto"
    }
  ]
  ```

---

#### **Listar Histórico de Consultas por CPF**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/inquiries/by-cpf/{cpf}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna uma lista paginada de todos os resultados de consultas de crédito que foram armazenados historicamente para um determinado CPF.

##### **Parâmetros de URL:**

| Parâmetro | Tipo     | Obrigatório | Descrição               |
| --------- | -------- | ----------- | ----------------------- |
| `cpf`     | `string` | Sim         | O CPF a ser consultado. |

##### **Respostas:**

- **`200 OK`**: Retorna uma lista paginada de objetos `Inquiries`.

---

### 5.5.2. Análise de Risco Avançada (Machine Learning)

Endpoints para gerenciar e consumir um modelo de machine learning para predição de risco de crédito.

#### **Obter Predição de Risco**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/inquiries/advanced-risk-analysis/predict/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Endpoint que recebe os dados de um cliente e utiliza o modelo de risco treinado para retornar uma predição (provavelmente um score ou uma classificação de risco).

---

#### **Upload de Dados para Treinamento (Excel)**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/inquiries/risk-analysis-data/upload/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Permite o upload de um arquivo Excel (`.xlsx`) contendo dados históricos para treinar ou atualizar o modelo de análise de risco.

##### **Corpo da Requisição:**

- O corpo deve conter o arquivo Excel. O endpoint espera um `content-type` de `application/json` com um campo `file` contendo a URL do arquivo ou `multipart/form-data`.

---

#### **Gerenciar Dados de Análise de Risco**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/inquiries/risk-analysis-data/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Endpoints para listar e adicionar novos registros ao dataset de análise de risco.

---

#### **Gerenciar um Registro de Análise de Risco**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`, `DELETE`
- **URL:** `/api/v1/inquiries/risk-analysis-data/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Ações de CRUD para um registro específico no dataset de análise de risco.

---

#### **Gerenciar Configurações do Modelo de Risco**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/inquiries/risk-analysis-config/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Endpoints para listar e criar configurações (hiperparâmetros) para o modelo de machine learning, como `learning_rate`, `batch_size`, etc.

---

#### **Gerenciar uma Configuração do Modelo**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`, `DELETE`
- **URL:** `/api/v1/inquiries/risk-analysis-config/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Ações de CRUD para um conjunto específico de configurações do modelo de risco.

### 5.6. Módulo: Gestão de Arquivos (Files)

Endpoints para gerenciar o upload, download e o ciclo de vida dos arquivos enviados por Cedentes e Sacados. A aplicação utiliza um S3-compatible object storage para armazenar os arquivos de forma segura.

---

### 5.6.1. Arquivos do Cedente (Assignor)

#### **Upload de Arquivo do Cedente**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/files/assignor/upload/`
- **Permissões:** `IsAuthenticated`, `IsAssignor | IsAdmin`.
- **Descrição:** Realiza o upload de um arquivo associado a um Cedente (Clínica). A requisição deve ser `multipart/form-data`.
- **Tipos de Arquivos (`type`):** `PARTNER_FRONT_RG_DOCUMENT`, `OPERATING_LICENSE`, `BANK_STATEMENT`, etc.
- **Categorias (`category`):** `PHOTO_DOCUMENTS`, `OPERATING_LICENSE`, `REVENUE`, `ADDRESS_PROOF`, etc.

---

#### **Listar e Baixar Arquivos do Cedente**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/files/assignor/{assignor_cnpj}/download/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna uma lista de todos os arquivos associados a um Cedente (pelo CNPJ), incluindo uma URL pré-assinada (`download_url`) para o download seguro de cada arquivo.

---

#### **Atualizar e Deletar Arquivo do Cedente**

- **Verbos HTTP:** `PUT`, `PATCH`, `DELETE`
- **URLs:**
  - Atualizar: `/api/v1/files/assignor/{id}/update/`
  - Deletar: `/api/v1/files/assignor/{id}/delete/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Permite a atualização do status de um arquivo do cedente (ex: de `PENDING` para `APPROVED`) e a sua remoção (soft-delete).

---

### 5.6.2. Arquivos do Sacado (Drawee)

#### **Upload de Arquivo do Sacado**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/files/upload/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Realiza o upload de um arquivo associado a um Sacado (Paciente). A requisição deve ser `multipart/form-data`. O `drawee` (ID do sacado) deve ser informado no corpo do form-data.
- **Tipos de Arquivos (`type`):** `cpf_document`, `front_rg_document`, `front_selfie`, `income_proof`, `residence_proof`, etc.

---

#### **Listar e Baixar Arquivos do Sacado**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/files/drawee/{drawee_id}/download/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Retorna uma lista de todos os arquivos associados a um Sacado (pelo seu ID), incluindo uma URL pré-assinada (`download_url`) para o download seguro de cada arquivo.

---

#### **Atualizar e Deletar Arquivo do Sacado**

- **Verbos HTTP:** `PUT`, `PATCH`, `DELETE`
- **URLs:**
  - Atualizar: `/api/v1/files/{id}/update/`
  - Deletar: `/api/v1/files/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Permite a atualização do status de um arquivo do sacado e a sua remoção (soft-delete).

---

#### **Download Genérico de Arquivo**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/files/download/{id}/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Endpoint genérico para obter a URL de download de um arquivo a partir do seu ID, sem a necessidade de especificar o cedente ou sacado.

### 5.7. Módulo: Dashboard

Endpoints que agregam dados de múltiplos módulos para fornecer uma visão geral do estado da plataforma.

---

#### **Obter Resumo Geral para o Dashboard**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/dashboard/summary/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Retorna um objeto complexo contendo um resumo de alto nível de várias áreas do sistema. É o principal endpoint para alimentar painéis administrativos com dados agregados sobre pré-cadastros, cedentes, sacados, contratos e faturamento.

##### **Corpo da Resposta (Response Body):**

A resposta é um objeto contendo múltiplos sub-objetos de resumo.

```json
{
  "pre_register_summary": {
    "pending": 10,
    "registered": 5,
    "rejected": 2,
    "total": 17
  },
  "assignor_summary": {
    "active": 15,
    "inactive": 2,
    "pending": 3,
    "total": 20
  },
  "drawee_summary": {
    "accepted": 50,
    "pending": 12,
    "rejected": 4,
    "total": 66
  },
  "contract_summary": {
    "PENDING": 8,
    "APPROVED": 40,
    "REPROVED": 3,
    "total": 51
  },
  "billing_summary": {
    "PENDING": 150,
    "PAID": 300,
    "CANCELED": 10,
    "total": 460
  },
  "procedure_summary": {
    "total_procedures": 25,
    "total_active_procedures": 22,
    "total_inactive_procedures": 3
  }
}
```

### 5.8. Módulo: Geolocalização

Endpoints relacionados a funcionalidades baseadas em localização.

---

#### **Calcular Distância entre Sacado e Cedente**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/geolocalization/calculate-drawee-assignor-distance/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Calcula a distância entre um Sacado e um Cedente com base em suas localizações geográficas já cadastradas e salva o resultado. Útil para funcionalidades como "encontrar a clínica mais próxima".

##### **Corpo da Requisição (Request Body):**

| Campo         | Tipo      | Obrigatório | Descrição      |
| :------------ | :-------- | :---------- | :------------- |
| `drawee_id`   | `integer` | Sim         | ID do Sacado.  |
| `assignor_id` | `integer` | Sim         | ID do Cedente. |

##### **Respostas:**

- **`201 Created`**:
  ```json
  {
    "message": "Distance calculated and saved successfully."
  }
  ```

### 5.9. Módulo: Mensageria (Messages)

Endpoints utilitários para o envio de notificações aos usuários através de diferentes canais.

---

### 5.9.1. E-mail

#### **Enviar E-mail Genérico**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/email/send/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Envia um e-mail através do SendGrid.
- **Corpo da Requisição:** `from_email`, `to_email`, `subject`, `html_content`.

---

### 5.9.2. SMS

#### **Enviar SMS Genérico**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/sms/send/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Envia uma mensagem SMS genérica através do Twilio.
- **Corpo da Requisição:** `to`, `body`.

#### **Reenviar Código de Verificação por SMS**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/sms/resend-verification-code/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Dispara o reenvio do código de verificação por SMS para um usuário durante a etapa de cadastro de dados pessoais.
- **Corpo da Requisição:** `person_id`.

#### **Verificar Código de Confirmação do Celular**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/sms/verify-phone-code/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Recebe e valida o código de confirmação que o usuário inseriu. Se o código for válido, atualiza o status `is_phone_confirmed` do usuário.
- **Corpo da Requisição:** `person` (ID), `phone_confirmation_code`.

---

### 5.9.3. WhatsApp

#### **Enviar Credenciais de Login por WhatsApp**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/whatsapp/send-drawee-login/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Envia as credenciais iniciais (usuário e senha) para um novo sacado via WhatsApp.
- **Corpo da Requisição:** `to`, `username`, `password`.

#### **Reenviar Credenciais de Login por WhatsApp**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/whatsapp/resend-drawee-login/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Dispara o reenvio das credenciais para o sacado, com base no ID do pré-cadastro.
- **Corpo da Requisição:** `pre_register_id`.

#### **Enviar Informações de Login por WhatsApp**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/whatsapp/send-login-info/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Endpoint alternativo para enviar credenciais de login para o sacado via WhatsApp, referenciando o pré-cadastro.
- **Corpo da Requisição:** `pre_register_id`.

#### **Enviar Mensagem Genérica por WhatsApp**

- **Verbo HTTP:** `POST`
- **URL:** `/api/v1/messages/whatsapp/send-generic-message/`
- **Permissões:** `IsAuthenticated`.
- **Descrição:** Envia uma mensagem de texto genérica para um número de WhatsApp.
- **Corpo da Requisição:** `to`, `body`.

### 5.10. Módulo: Constantes

Endpoints que fornecem dados constantes para serem usados em componentes de UI no front-end.

---

#### **Obter Listas de Constantes**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/constants/`
- **Permissões:** `AllowAny`.
- **Descrição:** Retorna um objeto contendo várias listas de constantes (estados, tipos de documentos, países, etc.), prontas para serem usadas em menus dropdown e outros componentes de formulário no front-end.

##### **Exemplo de Resposta:**

```json
{
  "states": [
    { "label": "Acre", "value": "AC" },
    { "label": "Alagoas", "value": "AL" }
  ],
  "document_types": [
    { "label": "Cadastro de Pessoas Físicas", "value": "CPF" }
  ],
  "issuing_institutions": [
    { "label": "Secretaria de Segurança Pública", "value": "SSP" }
  ],
  "countries": [{ "label": "Brazil", "value": "BR" }],
  "document_upload_types": [
    { "label": "Frente do RG", "value": "front_rg_document" }
  ]
}
```

### 5.11. Módulo: Gestão de Usuários (Admin)

Endpoints para o gerenciamento direto de contas de usuário, tipicamente por um administrador.

---

#### **Listar e Criar Usuários**

- **Verbos HTTP:** `GET`, `POST`
- **URL:** `/api/v1/users/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Permite que administradores listem todas as contas de usuário no sistema ou criem uma nova conta manualmente.

---

#### **Gerenciar um Usuário Específico**

- **Verbos HTTP:** `GET`, `PUT`, `PATCH`
- **URL:** `/api/v1/users/{id}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Permite que administradores visualizem, atualizem ou modifiquem parcialmente os dados de uma conta de usuário específica.

---

#### **Obter Usuário por Nome de Usuário**

- **Verbo HTTP:** `GET`
- **URL:** `/api/v1/users/by_username/{username}/`
- **Permissões:** `IsAuthenticated`, `IsAdmin`.
- **Descrição:** Permite que administradores busquem e retornem os dados de um usuário específico pelo seu `username`.

##### **Parâmetros de URL:**

| Parâmetro  | Tipo     | Descrição        |
| ---------- | -------- | ---------------- |
| `username` | `string` | Nome de usuário. |

##### **Respostas:**

- **`200 OK`**: Retorna o objeto de usuário completo.
- **`404 Not Found`**: Se o usuário com o `username` especificado não existir.

## 6. Integrações com Serviços Externos

Esta seção descreve os serviços de terceiros com os quais a aplicação se integra, detalhando a finalidade e o funcionamento de cada integração.

### 6.1. Amazon S3 (Simple Storage Service)

- **Módulo Responsável:** `file_manager`
- **Finalidade:** Armazenamento seguro, escalável e desacoplado de todos os arquivos e documentos enviados pelos usuários.
- **Funcionamento:** A aplicação utiliza a biblioteca `django-storages` com o backend `boto3` para se comunicar com um serviço de object storage compatível com a API do S3. Quando um usuário faz o upload de um arquivo (ex: a selfie do paciente para o contrato), o arquivo é enviado diretamente para um bucket S3. O sistema armazena apenas a referência (URL) do arquivo no banco de dados, nos modelos `DraweeSelfieContract` ou `S3File`. Isso evita o armazenamento de arquivos no servidor da aplicação, o que é uma boa prática para escalabilidade e segurança.

### 6.2. SendGrid

- **Módulo Responsável:** `messages`
- **Finalidade:** Envio de e-mails transacionais para os usuários da plataforma.
- **Funcionamento:** O `SendgridService` encapsula a lógica de comunicação com a API do SendGrid. Ele é invocado por outros serviços, como o `MessageService`, para enviar e-mails em momentos chave do fluxo de negócio. Exemplos incluem o envio de e-mails de boas-vindas, notificações sobre o status de um contrato, ou instruções para redefinição de senha.

### 6.3. Twilio

- **Módulo Responsável:** `messages`
- **Finalidade:** Envio de notificações via SMS para os usuários.
- **Funcionamento:** O `TwilioService` é responsável por interagir com a API do Twilio. O principal caso de uso identificado é durante o **Onboarding do Paciente**. Após a clínica realizar o pré-cadastro, o sistema utiliza este serviço para enviar uma mensagem SMS para o celular do paciente, contendo suas credenciais de acesso provisórias (usuário e senha) para que ele possa acessar a plataforma e completar seu cadastro.

### 6.4. CobExpress

- **Módulo Responsável:** `billing`
- **Finalidade:** Atua como o gateway de pagamento principal, responsável pela geração e gestão de boletos de cobrança.
- **Funcionamento:** O `CobexpressService` é o componente central para a integração financeira. Quando um administrador inicia o faturamento de um contrato, o `ChargeCreationService` itera sobre cada parcela e invoca o `CobexpressService`. Para cada parcela, este serviço monta uma requisição e a envia para a API do CobExpress. A API externa processa a requisição e retorna os dados do boleto gerado, como `linha_digitavel`, `codigo_barras` e um `id_boleto`, que são então salvos no banco de dados local no modelo `CobexpressCharge`.

### 6.5. BigDataCorp

- **Módulo Responsável:** `inquiries`
- **Finalidade:** Fornecer dados para a análise de risco de crédito, consultando informações de birôs de crédito sobre um determinado CPF.
- **Funcionamento:** A integração é realizada pelo `BigDataCorpInquiriesService`. Este serviço é acionado quando um administrador solicita uma análise de risco através do endpoint `GET /api/inquiries/consultation/{cpf}/`. O serviço se autentica na API da BigDataCorp e solicita um dataset específico (`partner_quod_credit_risk_details_person`) para o CPF informado. A resposta, um JSON detalhado com o perfil de crédito do indivíduo, é então armazenada no modelo `Inquiries` e retornada de forma formatada para o administrador.

### 6.6. Google Geocoding API (ou similar)

- **Módulo Responsável:** `geolocalization`
- **Finalidade:** Converter endereços textuais (rua, número, cidade) em coordenadas geográficas precisas (latitude e longitude).
- **Funcionamento:** O `GeocodingService` é responsável por essa funcionalidade. Durante o **Onboarding de uma Clínica**, o endereço fornecido no cadastro é passado para este serviço. O serviço, por sua vez, faz uma requisição a uma API de geocodificação externa (como a do Google Maps). A API retorna a latitude e longitude correspondentes ao endereço, que são então salvas no modelo `Geolocalization`, associadas à clínica. Isso permite futuras funcionalidades baseadas em localização, como encontrar a clínica mais próxima de um paciente.

## 7. Ambiente de Desenvolvimento Local

Esta seção fornece um guia passo a passo para configurar e executar o projeto `investmoney-backend` em um ambiente de desenvolvimento local.

### 7.1. Pré-requisitos

Antes de começar, certifique-se de que você tem as seguintes ferramentas instaladas em sua máquina:

- **Git:** Para clonar o repositório.
- **Docker e Docker Compose:** Para executar o banco de dados PostgreSQL em um contêiner.
- **Python 3.10+** e **pip:** Para gerenciar o ambiente e as dependências da aplicação.
- **Virtualenv** (ou outra ferramenta de ambiente virtual Python): Para isolar as dependências do projeto.

### 7.2. Configuração do Ambiente

1.  **Clone o Repositório:**

    ```bash
    git clone <URL_DO_REPOSITORIO>
    cd investmoney-backend
    ```

2.  **Crie um Arquivo de Variáveis de Ambiente:**

    O projeto utiliza um arquivo `.env` para carregar variáveis de ambiente sensíveis. Crie este arquivo na raiz do projeto. Ele não deve ser versionado no Git.

    ```bash
    touch .env
    ```

    Adicione as seguintes variáveis ao seu arquivo `.env`. Para o desenvolvimento local, muitas chaves de API podem ser valores fictícios, mas as configurações do banco de dados e `SECRET_KEY` são essenciais.

    ```dotenv
    # Django Core
    SECRET_KEY='django-insecure-sua-chave-secreta-aqui'
    DEBUG=True
    ALLOWED_HOSTS=localhost,127.0.0.1

    # Database (para o contêiner Docker)
    DATABASE_URL=postgres://postgres:postgres@localhost:5432/investmoney

    # AWS S3 (pode usar valores fictícios se não for testar uploads)
    AWS_ACCESS_KEY_ID=sua_access_key
    AWS_SECRET_ACCESS_KEY=sua_secret_key
    AWS_STORAGE_BUCKET_NAME=seu-bucket-name
    AWS_S3_REGION_NAME=us-east-1

    # SendGrid (pode usar valores fictícios se não for testar envio de e-mails)
    SENDGRID_API_KEY=sua_chave_sendgrid
    FROM_EMAIL=nao-responda@exemplo.com

    # Twilio (pode usar valores fictícios se não for testar envio de SMS)
    TWILIO_ACCOUNT_SID=seu_sid
    TWILIO_AUTH_TOKEN=seu_token
    TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886

    # BigDataCorp (para consultas de risco)
    BIGDATACORP_ACCESS_TOKEN=seu_token_bigdatacorp
    BIGDATACORP_TOKEN_ID=seu_id_token_bigdatacorp
    ```

3.  **Crie e Ative o Ambiente Virtual:**

    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

    _No Windows, o comando de ativação é `venv\Scripts\activate`._

4.  **Instale as Dependências Python:**

    ```bash
    pip install -r requirements.txt
    ```

### 7.3. Executando a Aplicação

1.  **Inicie o Banco de Dados com Docker:**

    O arquivo `docker-compose.yml` define um serviço de banco de dados PostgreSQL. Para iniciá-lo em segundo plano, execute:

    ```bash
    docker-compose up -d db
    ```

    Aguarde alguns segundos para que o contêiner do PostgreSQL esteja totalmente operacional. Você pode verificar os logs com `docker-compose logs -f db`.

2.  **Execute as Migrações do Banco de Dados:**

    Este comando irá criar todas as tabelas necessárias no banco de dados que você acabou de iniciar.

    ```bash
    python manage.py migrate
    ```

3.  **Popule os Dados Iniciais (Opcional, mas Recomendado):**

    O projeto possui comandos para popular o banco de dados com dados essenciais, como os papéis de usuário.

    ```bash
    python manage.py setup_roles
    python manage.py seed_data
    ```

4.  **Inicie o Servidor de Desenvolvimento:**

    ```bash
    python manage.py runserver
    ```

    Por padrão, o servidor estará acessível em `http://127.0.0.1:8000/`.

### 7.4. Verificando a Aplicação

- **API:** Você pode agora usar um cliente de API (como Postman, Insomnia ou `curl`) para interagir com os endpoints descritos na seção 5 deste documento.
- **Admin do Django:** Acesse `http://127.0.0.1:8000/admin/` para interagir com a interface de administração do Django. Você precisará criar um superusuário primeiro com `python manage.py createsuperuser`.
- **Documentação da API (Swagger/Redoc):** Verifique as URLs configuradas no projeto para visualizar a documentação da API gerada automaticamente.
