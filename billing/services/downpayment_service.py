from datetime import date, timedelta

class DownpaymentService:
    @staticmethod
    def calculate_due_date():
        due_date = date.today() + timedelta(days=3)
        if due_date.weekday() == 5:
            due_date = due_date + timedelta(days=2)
        elif due_date.weekday() == 6:
            due_date = due_date + timedelta(days=1)
        return due_date
    
    @staticmethod
    def create_request(request_data, due_date):
        request_copy = request_data.copy()
        request_copy['data_vencimento'] = due_date.strftime('%Y-%m-%d')
        request_copy['valor_documento'] = request_data['valor_entrada']
        request_copy['sequencial'] = 0
        request_copy.pop('numero_parcelas')
        request_copy.pop('valor_entrada')
        return request_copy
