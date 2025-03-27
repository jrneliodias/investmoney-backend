from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

label_value_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'label': openapi.Schema(type=openapi.TYPE_STRING, description='The human-readable name'),
        'value': openapi.Schema(type=openapi.TYPE_STRING, description='The machine-readable code')
    }
)

constants_response_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'states': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of states with label and value'
        ),
        'document_types': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of document types with label and value'
        ),
        'issuing_institutions': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of issuing institutions with label and value'
        ),
        'countries': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of countries with label and value'
        )
    }
)

example_constants_response = {
    'states': [
        {'label': 'Acre', 'value': 'AC'},
        {'label': 'Alagoas', 'value': 'AL'},
        # Add more examples as necessary...
    ],
    'document_types': [
        {'label': 'Cadastro de Pessoas Físicas', 'value': 'CPF'},
        {'label': 'Cadastro Nacional da Pessoa Jurídica', 'value': 'CNPJ'},
    ],
    'issuing_institutions': [
        {'label': 'Secretaria de Segurança Pública', 'value': 'SSP'},
        {'label': 'Departamento Estadual de Trânsito', 'value': 'DETRAN'},
    ],
    'countries': [
        {'label': 'Brazil', 'value': 'BR'},
        {'label': 'United States', 'value': 'US'},
    ],
    'document_upload_types': [
        {'label': 'Document', 'value': 'document'},
        {'label': 'Documento de CPF', 'value': 'cpf_document'},
        {'label': 'Frente do RG', 'value': 'front_rg_document'},
        {'label': 'Verso do RG', 'value': 'back_rg_document'},

    ]
}


drawee_register_status_schema = {
    "operation_description":
        """
        Retrieves various status indicators related to the user's registration process based on CPF.

        - **is_pre_register_created:** True if a PreRegister record exists for the CPF.
        - **is_pre_registered:** True if the PreRegister is in 'registered' status.
        - **is_personal_document_number_registered:** True if PersonalDocument for this CPF exists.
        - **is_person_created:** True if a Person record associated with the CPF exists.
        - **is_phone_confirmed:** Indicates if the user's phone number is verified.
        - **is_email_confirmed:** Indicates if the user's email is verified.
        - **is_drawee_created:** True if a Drawee record exists for the associated Person.
        - **drawee_status:** The status of the Drawee (string or None).
        - **is_all_documents_approved:** True if all uploaded documents have been approved.
        - **is_front_rg_uploaded:** True if the front of RG document is uploaded.
        - **is_front_rg_approved:** True if the front of RG document is approved.
        - **is_back_rg_uploaded:** True if the back of RG document is uploaded.
        - **is_back_rg_approved:** True if the back of RG document is approved.
        - **is_front_cnh_uploaded:** True if the front of CNH document is uploaded.
        - **is_front_cnh_approved:** True if the front of CNH document is approved.
        - **is_back_cnh_uploaded:** True if the back of CNH document is uploaded.
        - **is_back_cnh_approved:** True if the back of CNH document is approved.
        - **is_front_selfie_uploaded:** True if the front selfie is uploaded.
        - **is_front_selfie_approved:** True if the front selfie is approved.
        - **is_document_selfie_uploaded:** True if the document selfie is uploaded.
        - **is_document_selfie_approved:** True if the document selfie is approved.
        - **is_income_proof_uploaded:** True if the income proof document is uploaded.
        - **is_income_proof_approved:** True if the income proof document is approved.
        - **is_residence_proof_uploaded:** True if the residence proof document is uploaded.
        - **is_residence_proof_approved:** True if the residence proof document is approved.

        *Requires authentication.*
        """,
    "manual_parameters": [
        openapi.Parameter(
            name='user_cpf',
            in_=openapi.IN_PATH,
            type=openapi.TYPE_STRING,
            description="CPF (Brazilian Individual Taxpayer Registry Number) of the user",
            required=True
        )
    ],
    "responses": {
        200: openapi.Response(
            description="OK",
            examples={
                "application/json": {
                    "is_pre_register_created": True,
                    "is_pre_registered": True,
                    "is_personal_document_number_registered": True,
                    "is_person_created": True,
                    "is_phone_confirmed": False,
                    "is_email_confirmed": True,
                    "is_drawee_created": True,
                    "drawee_status": "active",
                    "is_all_documents_approved": False,
                    "is_front_rg_uploaded": True,
                    "is_front_rg_approved": True,
                    "is_back_rg_uploaded": True,
                    "is_back_rg_approved": False,
                    "is_front_cnh_uploaded": False,
                    "is_front_cnh_approved": False,
                    "is_back_cnh_uploaded": False,
                    "is_back_cnh_approved": False,
                    "is_front_selfie_uploaded": True,
                    "is_front_selfie_approved": True,
                    "is_document_selfie_uploaded": True,
                    "is_document_selfie_approved": True,
                    "is_income_proof_uploaded": True,
                    "is_income_proof_approved": False,
                    "is_residence_proof_uploaded": True,
                    "is_residence_proof_approved": True
                }
            },
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    "is_pre_register_created": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if a pre-registration record exists for the given CPF."
                    ),
                    "is_pre_registered": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the user is pre-registered (status == 'registered')."
                    ),
                    "is_personal_document_number_registered": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if a PersonalDocument record exists with this CPF."
                    ),
                    "is_person_created": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if a Person record is linked to this CPF."
                    ),
                    "is_phone_confirmed": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the user's phone number is confirmed."
                    ),
                    "is_email_confirmed": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the user's email address is confirmed."
                    ),
                    "is_drawee_created": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if a Drawee record is associated with this person."
                    ),
                    "drawee_status": openapi.Schema(
                        type=openapi.TYPE_STRING,
                        description="The status of the drawee (e.g., 'active', 'inactive', or None if no drawee)."
                    ),
                    "is_all_documents_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if all uploaded documents have been approved."
                    ),
                    "is_front_rg_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the front of RG document is uploaded."
                    ),
                    "is_front_rg_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the front of RG document is approved."
                    ),
                    "is_back_rg_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the back of RG document is uploaded."
                    ),
                    "is_back_rg_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the back of RG document is approved."
                    ),
                    "is_front_cnh_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the front of CNH document is uploaded."
                    ),
                    "is_front_cnh_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the front of CNH document is approved."
                    ),
                    "is_back_cnh_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the back of CNH document is uploaded."
                    ),
                    "is_back_cnh_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the back of CNH document is approved."
                    ),
                    "is_front_selfie_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the front selfie is uploaded."
                    ),
                    "is_front_selfie_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the front selfie is approved."
                    ),
                    "is_document_selfie_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the document selfie is uploaded."
                    ),
                    "is_document_selfie_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the document selfie is approved."
                    ),
                    "is_income_proof_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the income proof document is uploaded."
                    ),
                    "is_income_proof_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the income proof document is approved."
                    ),
                    "is_residence_proof_uploaded": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the residence proof document is uploaded."
                    ),
                    "is_residence_proof_approved": openapi.Schema(
                        type=openapi.TYPE_BOOLEAN,
                        description="Indicates if the residence proof document is approved."
                    ),
                }
            )
        ),
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found"
    }
}
