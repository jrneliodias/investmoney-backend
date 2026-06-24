# investmoney-backend

> **Backend de uma plataforma financeira para antecipação de crédito no setor de saúde**, conectando clínicas odontológicas/médicas (Cedentes) a pacientes que precisam financiar procedimentos (Sacados).

---

## Stack

![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=flat&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django_5-092E20?style=flat&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST_Framework-red?style=flat)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![JWT](https://img.shields.io/badge/JWT_Auth-000000?style=flat&logo=jsonwebtokens)
![AWS S3](https://img.shields.io/badge/AWS_S3-FF9900?style=flat&logo=amazons3&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![Fly.io](https://img.shields.io/badge/Deploy-Fly.io-7C3AED?style=flat)

---

## O que é o projeto

A plataforma gerencia o ciclo completo de uma operação de crédito médico:

1. **Onboarding da clínica** — cadastro com geolocalização automática via geocoding
2. **Pré-cadastro do paciente** — iniciado pela clínica, com envio de credenciais por SMS/WhatsApp (Twilio)
3. **Análise de risco de crédito** — integração com a BigDataCorp para consulta do perfil financeiro do paciente
4. **Simulação e contrato** — o paciente aceita as condições do financiamento e assina digitalmente com selfie
5. **Geração de boletos** — integração com o gateway CobExpress para emissão e controle das parcelas
6. **Dashboard** — agregação de dados financeiros e operacionais para administradores

---

## Arquitetura

A aplicação é monolítica com forte organização modular, seguindo Django apps isolados por domínio de negócio:

```
investmoney-backend/
├── authentication/     # JWT, grupos de permissão, controle de acesso por role
├── assignor/           # Clínicas: cadastro, procedimentos, documentos, banco
├── drawee/             # Pacientes: pré-cadastro, dados pessoais, onboarding
├── contracts/          # Simulações, contratos, verificação de identidade (selfie + S3)
├── billing/            # Cobranças, parcelas, integração CobExpress
├── inquiries/          # Análise de risco (BigDataCorp) + modelo de ML interno
├── file_manager/       # Upload/download de documentos via AWS S3
├── geolocalization/    # Cálculo de distância e geocoding de endereços
├── dashboard/          # Endpoints de sumário para painéis administrativos
├── messages/           # Abstração de notificações: e-mail (SendGrid), SMS/WhatsApp (Twilio)
└── utils/              # Paginação customizada, helpers e constantes compartilhadas
```

**Padrões adotados:**
- **Service Layer** — regras de negócio complexas ficam em `services/`, mantendo as views limpas
- **Transações atômicas** — criações multi-modelo protegidas com `atomic()` e rollback explícito em falha
- **Filtros avançados** — `django-filter` para filtragem flexível em todos os endpoints de listagem
- **Paginação customizada** — response padronizado com metadados de navegação

---

## Integrações externas

| Serviço | Finalidade |
|---|---|
| **BigDataCorp** | Análise de risco de crédito por CPF (dataset `partner_quod_credit_risk_details_person`) |
| **CobExpress** | Gateway de pagamento para emissão de boletos (linha digitável, código de barras) |
| **AWS S3** | Armazenamento de documentos e selfies dos pacientes |
| **SendGrid** | Envio de e-mails transacionais |
| **Twilio** | SMS e WhatsApp para notificações aos pacientes |
| **Geocoding API** | Geocodificação de endereços de clínicas para cálculo de distância |

---

## Features técnicas de destaque

### Análise de risco com Machine Learning
Além da consulta externa à BigDataCorp, o sistema possui um módulo interno de ML usando **Scikit-learn** para predição de risco de crédito. Admins podem:
- Fazer upload de datasets históricos em Excel para treinar o modelo
- Configurar hiperparâmetros do modelo via API
- Obter predições em tempo real

### Onboarding multi-etapa com consistência garantida
O cadastro de uma clínica envolve a criação de `User`, `Assignor`, `Address` e `Geolocalization` em sequência. Em caso de falha em qualquer etapa, uma função de limpeza desfaz todos os registros criados, evitando dados órfãos no banco.

### Controle de acesso baseado em roles
Três perfis com permissões distintas (`admin`, `assignor`, `drawee`) implementados via **grupos Django** e **permissões customizadas no DRF**, sem depender de bibliotecas externas.

### Funil de onboarding rastreável
Endpoint dedicado que retorna flags booleanas indicando o progresso do paciente em cada etapa do cadastro, permitindo ao front-end guiar o usuário de forma precisa.

---

## Como rodar localmente

**Pré-requisitos:** Docker, Python 3.12+

```bash
# Subir o banco de dados
docker-compose up -d

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env  # edite com suas credenciais

# Aplicar migrações e rodar
python manage.py migrate
python manage.py runserver
```

A documentação interativa da API estará disponível em `http://localhost:8000/swagger/`.

---

## Deploy

A aplicação é implantada na **Fly.io** via Docker, com:
- Auto-scaling configurado (incluindo scale-to-zero)
- Migrações aplicadas automaticamente no processo de deploy
- Variáveis sensíveis gerenciadas como secrets no ambiente de produção

---

## Testes

```bash
pytest
```

Cada app possui uma pasta `tests/` com testes de unidade e integração cobrindo os principais fluxos de negócio.
