import pandas as pd
from sklearn.model_selection import train_test_split
from imblearn.over_sampling import SMOTE
from inquiries.enums.risk_analysis_enum import RiskAnalysisTraininingColumns
from inquiries.services.advanced_inquiry_service import AdvancedInquiryService
from inquiries.services.risk_analysis_setup_service import RiskAnalysisSetupService
from inquiries.services.logistic_regression_service import evaluate_model, make_predictions, remove_columns, train_logistic_regression, external_predict


class AdvancedRiskAnalysisService:
    def __init__(self):
        self.data = AdvancedInquiryService.retrieve_risk_analysis_dataframe()
        self.config = RiskAnalysisSetupService.get_latest_config()

    def analysis_process(self, external_data_input):
        """Service for advanced risk analysis"""

        # Removemos apenas a coluna 'NOME' do conjunto de treinamento, mas mantemos 'CPF'
        self.data = remove_columns(
            self.data, [RiskAnalysisTraininingColumns.NOME.value])

        # Define o target e as features.
        # As features serão todas as colunas, exceto o target 'REPROVADO' e 'CPF'
        target = RiskAnalysisTraininingColumns.REPROVADO.value
        removed_columns = [
            target,
            RiskAnalysisTraininingColumns.CPF.value,
            RiskAnalysisTraininingColumns.CREATED_AT.value,
            RiskAnalysisTraininingColumns.UPDATED_AT.value
        ]

        features = [
            col for col in self.data.columns if col not in removed_columns]

        # Converte as features para numérico e separa linhas com valores inválidos
        # for col in features:
        #     data[col] = pd.to_numeric(data[col], errors='coerce')

        # Se houver linhas com dados inválidos (por exemplo, valores "{}"), salve-as em um arquivo separado
        # invalid_rows = data[data[features].isna().any(axis=1)]
        # if not invalid_rows.empty:
        #     invalid_rows.to_excel("invalid_rows.xlsx", index=False)
        #     print(f"{len(invalid_rows)} linhas removidas por conter valores inválidos foram salvas em 'routes/excel/invalid_rows.xlsx'.")

        # Remove as linhas inválidas
        self.data = self.data.dropna(subset=features)

        # --- Grid Search (mantida para uso futuro) ---
        # param_grid = {
        #     'learning_rate': [0.001, 0.005, 0.01],
        #     'num_iterations': [1500, 2000, 3000],
        #     'batch_size': [10, 20, 50],
        #     'lambda_reg': [0.001, 0.01, 0.1]
        # }
        # best_params, best_f1 = grid_search_cv_logistic_regression(data, features, target, param_grid, n_splits=5, random_state=42)
        # print("Grid Search finalizou. Usando os melhores parâmetros do grid search.")

        # --- Utilizando os melhores parâmetros conhecidos ---
        print("Usando os parâmetros fixos:")
        print(self.config)

        # Divide os dados em treino e teste (para avaliação final)
        X_train, X_test, y_train, y_test = train_test_split(
            self.data, self.data[target], test_size=self.config['test_size'], random_state=self.config['random_state'])

        # Para treinamento, removemos a coluna 'CPF' (pois não é uma feature) do conjunto de treino
        train_data = X_train.drop(
            columns=[RiskAnalysisTraininingColumns.CPF.value])
        # Aplica SMOTE para balancear o conjunto de treino
        smote = SMOTE(random_state=self.config['random_state'])
        X_train_res, y_train_res = smote.fit_resample(train_data, y_train)
        train_data_balanced = pd.DataFrame(X_train_res, columns=features)
        train_data_balanced[target] = y_train_res

        # Treina o modelo final com os parâmetros fixos
        weights, scaler = train_logistic_regression(
            train_data_balanced, features, target,
            learning_rate=self.config['learning_rate'],
            num_iterations=self.config['num_iterations'],
            batch_size=self.config['batch_size'],
            lambda_reg=self.config['lambda_reg'],
            random_state=self.config['random_state']
        )

        weights_dict = {
            "intercept": weights[0],
        }

        for i, feat in enumerate(features):
            weights_dict[feat] = weights[i + 1]

        print("\nPesos Treinados (Modelo Final):")
        for i, feat in enumerate(['Intercept'] + features):
            print(f"Peso para {feat}: {weights[i]}")

        # Realiza previsões no conjunto de teste (avaliação interna)
        predictions = make_predictions(X_test, features, scaler, weights)
        print("\nExemplo de Previsões (Conjunto de Teste):")
        print(predictions.head())

        acc, prec, rec, f1, cm = evaluate_model(
            X_test, y_test, features, scaler, weights)
        print("\nMétricas no Conjunto de Teste:")
        print(f"Accuracy:  {acc:.3f}")
        print(f"Precision: {prec:.3f}")
        print(f"Recall:    {rec:.3f}")
        print(f"F1 Score:  {f1:.3f}")
        print("Confusion Matrix:")
        print(cm)

        response = {
            "params_config": self.config,
            "trained_weights": weights_dict,
            "metrics": {
                "accuracy": acc,
                "precision": prec,
                "recall": rec,
                "f1_score": f1,
                "confusion_matrix": cm.tolist()
            },
            "features": features
        }

        # Exemplo de utilização da função external_predict:
        # Suponha que você tenha uma planilha externa com os dados em './routes/excel/external_data.xlsx'
        # external_file_path = 'external_data.xlsx'
        external_predictions = external_predict(
            external_data_input, features, scaler, weights)
        print("\nExemplo de Previsões para Dados Externos (com CPF):")
        print(external_predictions.head())

        response["external_prediction"] = external_predictions.to_dict(
            orient="records")

        return response
