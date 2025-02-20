import random
import re


def generate_cpf():
    """
    Generate a random valid CPF number.
    """
    # Generate the first 9 random digits
    cpf = [random.randint(0, 9) for _ in range(9)]

    # Calculate the first check digit (10th digit)
    sum_first_digit = sum([(10 - i) * cpf[i] for i in range(9)])
    first_check_digit = (sum_first_digit * 10) % 11
    if first_check_digit == 10:
        first_check_digit = 0
    cpf.append(first_check_digit)

    # Calculate the second check digit (11th digit)
    sum_second_digit = sum([(11 - i) * cpf[i] for i in range(10)])
    second_check_digit = (sum_second_digit * 10) % 11
    if second_check_digit == 10:
        second_check_digit = 0
    cpf.append(second_check_digit)

    return ''.join(map(str, cpf))


def format_duplicate_identification_number_error_message(error_message):
    match = re.search(r'\(identification_number\)=\((\d+)\)', error_message)
    if match:
        identification_number = match.group(1)
        return f"O documento com número {identification_number} já existe."
    else:
        return "Nenhum número foi encontrado na mensagem."
