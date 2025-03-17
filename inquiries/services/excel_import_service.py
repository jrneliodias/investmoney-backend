import pandas as pd
from typing import List, Dict, Any
from django.db import transaction
from inquiries.models.analysis_risk import AnalysisRisk


class ExcelImportService:
    """
    Serviço para importar dados de um arquivo Excel para a tabela AnalysisRisk
    """

    @classmethod
    @transaction.atomic
    def import_analysis_risk_data(cls, file) -> Dict[str, Any]:
        """
        Importa dados de um arquivo Excel para a tabela AnalysisRisk
        """
        try:
            df = pd.read_excel(file)

            required_columns = [
                'CPF', 'Score de Crédito', 'Rating de Crédito',
                'Registro Mínimo', 'Consultas', 'Indicador Negativo',
                'Indicador de Consulta', 'Valor Total Endividamento',
                'Total de Consultas ultimos 30 dias', 'Patrimônio',
                'Renda Estimada', 'Empregado', 'Recebendo Assistência',
                'Score Financeiro', 'Nível de Risco', 'NOME', 'REPROVADO'
            ]

            missing_columns = [
                col for col in required_columns if col not in df.columns]
            if missing_columns:
                return {
                    'success': False,
                    'message': f"Missing required columns: {', '.join(missing_columns)}"
                }
            records_created = 0
            records_updated = 0
            errors = []

            for index, row in df.iterrows():
                try:
                    # Check if record with this CPF already exists
                    cpf = str(row['CPF'])
                    obj, created = AnalysisRisk.objects.update_or_create(
                        cpf=cpf,
                        defaults={
                            'score_de_credito': int(row['Score de Crédito']),
                            'rating_de_credito': float(row['Rating de Crédito']),
                            'registro_minimo': bool(row['Registro Mínimo']),
                            'consultas': int(row['Consultas']),
                            'indicador_negativo': bool(row['Indicador Negativo']),
                            'indicador_de_consulta': bool(row['Indicador de Consulta']),
                            'valor_total_endividamento': float(row['Valor Total Endividamento']),
                            'total_de_consultas_ultimos_30_dias': int(row['Total de Consultas ultimos 30 dias']),
                            'patrimonio': float(row['Patrimônio']),
                            'renda_estimada': float(row['Renda Estimada']),
                            'empregado': bool(row['Empregado']),
                            'recebendo_assistencia': bool(row['Recebendo Assistência']),
                            'score_financeiro': float(row['Score Financeiro']),
                            'nivel_de_risco': float(row['Nível de Risco']),
                            'nome': str(row['NOME']),
                            'reprovado': bool(row['REPROVADO']),
                        }
                    )

                    if created:
                        records_created += 1
                    else:
                        records_updated += 1

                except Exception as e:
                    errors.append(
                        f"Error on row {index+1} (CPF: {row.get('CPF', 'unknown')}): {str(e)}")

            # Return results
            return {
                'success': True,
                'records_created': records_created,
                'records_updated': records_updated,
                'total_processed': records_created + records_updated,
                'errors': errors
            }

        except Exception as e:
            return {
                'success': False,
                'message': f"Error processing file: {str(e)}"
            }
