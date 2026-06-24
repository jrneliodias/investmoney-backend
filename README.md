# investmoney-backend

> Backend for a **financial platform for medical credit anticipation**, connecting healthcare clinics (Assignors) to patients financing medical and dental procedures (Drawees).

---

## Tech Stack

![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=flat&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django_5-092E20?style=flat&logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django_REST_Framework-red?style=flat)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![JWT](https://img.shields.io/badge/JWT_Auth-000000?style=flat&logo=jsonwebtokens)
![AWS S3](https://img.shields.io/badge/AWS_S3-FF9900?style=flat&logo=amazons3&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![Fly.io](https://img.shields.io/badge/Deploy-Fly.io-7C3AED?style=flat)

---

## Overview

The platform manages the full lifecycle of a medical credit operation:

1. **Clinic onboarding** — registration with automatic geocoding for location tracking
2. **Patient pre-registration** — initiated by the clinic, with credentials sent via SMS/WhatsApp (Twilio)
3. **Credit risk analysis** — integration with BigDataCorp to query the patient's financial profile
4. **Simulation & contract** — patient accepts financing terms and signs digitally with a selfie
5. **Billing** — integration with the CobExpress payment gateway for installment generation and control
6. **Dashboard** — financial and operational data aggregation for administrators

---

## Architecture

The application is monolithic with strong modular organization, structured around Django apps isolated by business domain:

```
investmoney-backend/
├── authentication/     # JWT, permission groups, role-based access control
├── assignor/           # Clinics: registration, procedures, documents, bank data
├── drawee/             # Patients: pre-registration, personal data, onboarding funnel
├── contracts/          # Simulations, contracts, identity verification (selfie + S3)
├── billing/            # Charges, installments, CobExpress integration
├── inquiries/          # Risk analysis (BigDataCorp) + internal ML model
├── file_manager/       # Document upload/download via AWS S3
├── geolocalization/    # Distance calculation and address geocoding
├── dashboard/          # Summary endpoints for admin panels
├── messages/           # Notification abstraction: email (SendGrid), SMS/WhatsApp (Twilio)
└── utils/              # Custom pagination, shared helpers and constants
```

**Key patterns:**
- **Service Layer** — complex business rules live in `services/`, keeping views clean and focused on HTTP flow
- **Atomic transactions** — multi-model creations protected with `atomic()` and explicit rollback on failure
- **Advanced filtering** — `django-filter` for flexible filtering across all listing endpoints
- **Custom pagination** — standardized response format with navigation metadata

---

## External Integrations

| Service | Purpose |
|---|---|
| **BigDataCorp** | Credit risk analysis by CPF (dataset `partner_quod_credit_risk_details_person`) |
| **CobExpress** | Payment gateway for bill generation (barcode, payment line) |
| **AWS S3** | Storage for patient documents and selfies |
| **SendGrid** | Transactional email delivery |
| **Twilio** | SMS and WhatsApp notifications to patients |
| **Geocoding API** | Clinic address geocoding for distance calculation |

---

## Notable Technical Features

### Machine Learning for Credit Risk
Beyond the external BigDataCorp query, the system includes an internal ML module built with **Scikit-learn** for credit risk prediction. Admins can:
- Upload historical datasets via Excel to train the model
- Configure model hyperparameters through the API
- Get real-time risk predictions per patient

### Multi-step Onboarding with Data Consistency
Clinic registration creates `User`, `Assignor`, `Address`, and `Geolocalization` objects in sequence. If any step fails, a cleanup function rolls back all previously created records, preventing orphaned or inconsistent data in the database.

### Role-based Access Control
Three distinct permission profiles (`admin`, `assignor`, `drawee`) implemented via **Django groups** and **custom DRF permission classes**, without relying on third-party libraries.

### Trackable Onboarding Funnel
A dedicated endpoint returns boolean flags for each step of the patient registration funnel, allowing the frontend to guide users precisely through the process.

---

## Running Locally

**Requirements:** Docker, Python 3.12+

```bash
# Start the database
docker-compose up -d

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env  # fill in your credentials

# Apply migrations and run
python manage.py migrate
python manage.py runserver
```

Interactive API documentation available at `http://localhost:8000/swagger/`.

---

## Deploy

The application is deployed to **Fly.io** via Docker, with:
- Auto-scaling configured (including scale-to-zero)
- Database migrations applied automatically during the deploy process
- Sensitive variables managed as secrets in the production environment

---

## Tests

```bash
pytest
```

Each app has a `tests/` directory covering unit and integration tests for the main business flows.
