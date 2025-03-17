import pandas as pd
from django.core.management.base import BaseCommand
from django.utils.translation import gettext_lazy as _
from inquiries.models.analysis_risk import AnalysisRisk


class Command(BaseCommand):
    help = _('Importa dados de um arquivo Excel para a tabela AnalysisRisk')

    def add_arguments(self, parser):
        parser.add_argument('file_path', type=str,
                            help=_('Caminho do arquivo Excel'))

    def handle(self, *args, **kwargs):
        file_path = kwargs['file_path']

        try:
            # Ler o arquivo Excel
            df = pd.read_excel(file_path)

            # Iterar sobre as linhas do DataFrame
            for index, row in df.iterrows():
                AnalysisRisk.objects.create(
                    cpf=str(row['CPF']),
                    score_de_credito=int(row['Score de Crédito']),
                    rating_de_credito=float(row['Rating de Crédito']),
                    registro_minimo=bool(row['Registro Mínimo']),
                    consultas=int(row['Consultas']),
                    indicador_negativo=bool(row['Indicador Negativo']),
                    indicador_de_consulta=bool(row['Indicador de Consulta']),
                    valor_total_endividamento=float(
                        row['Valor Total Endividamento']),
                    total_de_consultas_ultimos_30_dias=int(
                        row['Total de Consultas ultimos 30 dias']),
                    patrimonio=float(row['Patrimônio']),
                    renda_estimada=float(row['Renda Estimada']),
                    empregado=bool(row['Empregado']),
                    recebendo_assistencia=bool(row['Recebendo Assistência']),
                    score_financeiro=float(row['Score Financeiro']),
                    nivel_de_risco=float(row['Nível de Risco']),
                    nome=str(row['NOME']),
                    reprovado=bool(row['REPROVADO']),
                )

            self.stdout.write(self.style.SUCCESS(
                _('Dados importados com sucesso!')))

        except Exception as e:
            self.stdout.write(self.style.ERROR(
                _(f'Erro ao importar dados: {str(e)}')))
