import re
from rest_framework import serializers


def validate_phone_number(phone):
    """
    Custom validator to check that phone number is 13 characters long and contains only digits.
    """
    # verify if sixth digit is 9
    if phone[5] == '9':
        raise serializers.ValidationError(
            "The phone number must not start with '9'.")

    if len(phone) != 13:
        raise serializers.ValidationError(
            "The phone number must have exactly 13 characters.")

    if not phone[1:].isdigit():
        raise serializers.ValidationError(
            "Phone number must contain only digits after '+'.")

    if not phone.startswith('+'):
        raise serializers.ValidationError("Phone number must start with '+'.")

    if not phone.startswith('+55'):
        raise serializers.ValidationError(
            "Phone number must start with '+55'.")

    return phone


def validate_cep(cep):
    """
    Custom validator to check that cep number is 8 characters long and contains only digits.
    """
    if len(cep) != 8:
        raise serializers.ValidationError(
            "The cep number must have exactly 8 characters.")

    if not re.match(r'^\d{8}$', cep):
        raise serializers.ValidationError(
            "The cep number must contain only digits.")

    return cep


def validate_cpf(cpf):
    """
    Validates a Brazilian CPF.
    :param cpf: str
    :return: bool
    """
    # Remove any non-numeric characters
    cpf = re.sub(r'\D', '', cpf)

    # CPF must be 11 digits long
    if len(cpf) != 11:
        raise serializers.ValidationError(
            {"identification_number": "CPF must have exactly 11 digits."})

    # Check if CPF is a sequence of the same number (which is invalid)
    if cpf == cpf[0] * len(cpf):
        raise serializers.ValidationError(
            {"identification_number": "Invalid CPF: it contains repeated digits."})

    # Calculate the first verification digit
    sum_1 = sum(int(cpf[i]) * (10 - i) for i in range(9))
    first_digit = (sum_1 * 10 % 11) if (sum_1 * 10 % 11) != 10 else 0

    # Calculate the second verification digit
    sum_2 = sum(int(cpf[i]) * (11 - i) for i in range(10))
    second_digit = (sum_2 * 10 % 11) if (sum_2 * 10 % 11) != 10 else 0

    # Validate the verification digits
    if not (first_digit == int(cpf[9]) and second_digit == int(cpf[10])):
        raise serializers.ValidationError(
            {"identification_number": "Invalid CPF: verification digits do not match."})

    return cpf


def validate_cnpj(cnpj):
    """
    Validates a Brazilian CNPJ.
    :param cnpj: str
    :return: bool
    """
    # Remove any non-numeric characters
    cnpj = re.sub(r'\D', '', cnpj)

    # CNPJ must be 14 digits long
    if len(cnpj) != 14:
        raise serializers.ValidationError(
            {"cnpj": "CNPJ must have exactly 14 digits."})

    # Check if CNPJ is a sequence of the same number (which is invalid)
    if cnpj == cnpj[0] * len(cnpj):
        raise serializers.ValidationError(
            {"cnpj": "Invalid CNPJ: it contains repeated digits."})

    # Multiplier patterns for CNPJ validation
    multipliers_first = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    multipliers_second = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

    def calculate_verification_digit(cnpj, multipliers):
        total_sum = sum(int(cnpj[i]) * multipliers[i]
                        for i in range(len(multipliers)))
        remainder = total_sum % 11
        return 0 if remainder < 2 else 11 - remainder

    # Calculate the first verification digit
    first_digit = calculate_verification_digit(cnpj[:12], multipliers_first)
    if first_digit != int(cnpj[12]):
        raise serializers.ValidationError(
            {"cnpj": "Invalid CNPJ: first verification digit does not match."})

    # Calculate the second verification digit
    second_digit = calculate_verification_digit(cnpj[:13], multipliers_second)
    if second_digit != int(cnpj[13]):
        raise serializers.ValidationError(
            {"cnpj": "Invalid CNPJ: second verification digit does not match."})

    return cnpj


def validate_CPF_and_RG_is_present(documents):
    """
    Custom validation to ensure that personal_documents contains at least one valid CPF and RG.
    """
    has_cpf = False
    has_rg = False

    # Check each document in personal_documents
    for document in documents:
        doc_type = document.get('type_doc')
        identification_number = document.get('identification_number')

        if doc_type == 'CPF':
            # Validate CPF format and check logic
            # Assuming you have a `validate_cpf` function
            if validate_cpf(identification_number):
                has_cpf = True
            else:
                raise serializers.ValidationError(
                    {"CPF": "Invalid CPF number."})

        elif doc_type == 'RG':
            # Validate RG (you can add more checks if needed)
            if identification_number and len(identification_number) > 0:
                has_rg = True
            else:
                raise serializers.ValidationError({"RG": "Invalid RG number."})

    # Ensure both CPF and RG are present
    if not has_cpf:
        raise serializers.ValidationError(
            "At least one valid CPF is required.")
    if not has_rg:
        raise serializers.ValidationError("At least one valid RG is required.")

    return documents  # Return the validated documents


def validate_email(email):
    """
    Validate email format.
    """
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        raise serializers.ValidationError("Invalid email format.")
    return email
