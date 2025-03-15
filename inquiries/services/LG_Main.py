import numpy as np
import pandas as pd
from itertools import product
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold, train_test_split
from imblearn.over_sampling import SMOTE
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from inquiries.enums.risk_analysis_enum import RiskAnalysisTraininingColumns
from inquiries.services.advanced_inquiry_service import AdvancedInquiryService

# Função sigmoid com clipping para evitar overflow numérico


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -250, 250)))


def adjust_weights(method="add", feature_index=0, value=0.1):
    """
    Ajusta manualmente os pesos.
    Essa função está mantida para uso futuro, mas não é chamada atualmente.
    """
    global adjustable_weights
    if method == "add":
        adjustable_weights[feature_index] += value
    elif method == "multiply":
        adjustable_weights[feature_index] *= value
    else:
        raise ValueError("Método inválido. Use 'add' ou 'multiply'.")


def train_logistic_regression(data, features, target,
                              learning_rate=0.001, num_iterations=1500, batch_size=10,
                              lambda_reg=0.001, random_state=42):
    """
    Treina a regressão logística usando SGD com regularização L2.
    """
    np.random.seed(random_state)
    X = data[features].values
    y = data[target].values

    # Padroniza as features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Adiciona uma coluna de intercepto
    intercept = np.ones((X_scaled.shape[0], 1))
    X_scaled_intercept = np.hstack((intercept, X_scaled))

    # Inicializa os pesos
    weights = np.zeros(X_scaled_intercept.shape[1])

    # Treinamento via Gradiente Descendente Estocástico (SGD)
    for i in range(num_iterations):
        indices = np.arange(X_scaled_intercept.shape[0])
        np.random.shuffle(indices)
        X_shuffled = X_scaled_intercept[indices]
        y_shuffled = y[indices]
        for start in range(0, X_shuffled.shape[0], batch_size):
            end = start + batch_size
            batch_X = X_shuffled[start:end]
            batch_y = y_shuffled[start:end]

            z = np.dot(batch_X, weights)
            y_hat = sigmoid(z)

            # Calcula o gradiente médio do batch
            gradient = np.dot(batch_X.T, (y_hat - batch_y)) / batch_size
            # Aplica regularização L2 (exceto para o intercepto)
            gradient[1:] += lambda_reg * weights[1:]

            weights -= learning_rate * gradient

    return weights, scaler


def evaluate_model(X_val, y_val, features, scaler, weights):
    """
    Avalia o modelo no conjunto de validação.
    Retorna as métricas: acurácia, precisão, recall, F1 Score e a matriz de confusão.
    """
    X = X_val[features].values
    X_scaled = scaler.transform(X)
    intercept = np.ones((X_scaled.shape[0], 1))
    X_scaled_intercept = np.hstack((intercept, X_scaled))
    probabilities = sigmoid(np.dot(X_scaled_intercept, weights))
    predictions = (probabilities >= 0.5).astype(int)

    acc = accuracy_score(y_val, predictions)
    prec = precision_score(y_val, predictions, zero_division=0)
    rec = recall_score(y_val, predictions, zero_division=0)
    f1 = f1_score(y_val, predictions, zero_division=0)
    cm = confusion_matrix(y_val, predictions)

    return acc, prec, rec, f1, cm


def cross_train_model(data, features, target, params, n_splits=5, random_state=42):
    """
    Realiza K-Fold cross validation com os hiperparâmetros fornecidos.
    Em cada fold:
      - Aplica SMOTE no conjunto de treino.
      - Treina o modelo.
      - Avalia o desempenho no conjunto de validação.
    Retorna as médias das métricas.
    """
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=random_state)
    accuracies, precisions, recalls, f1s = [], [], [], []

    for train_index, val_index in kf.split(data):
        train_fold = data.iloc[train_index].copy()
        val_fold = data.iloc[val_index].copy()

        # Aplica SMOTE no conjunto de treino
        X_train_fold = train_fold[features]
        y_train_fold = train_fold[target]
        smote = SMOTE(random_state=random_state)
        X_train_res, y_train_res = smote.fit_resample(
            X_train_fold, y_train_fold)
        train_fold_balanced = pd.DataFrame(X_train_res, columns=features)
        train_fold_balanced[target] = y_train_res

        # Treina o modelo com os hiperparâmetros fornecidos
        weights, scaler = train_logistic_regression(
            train_fold_balanced, features, target,
            learning_rate=params["learning_rate"],
            num_iterations=params["num_iterations"],
            batch_size=params["batch_size"],
            lambda_reg=params["lambda_reg"],
            random_state=random_state
        )

        # Avalia no conjunto de validação
        acc, prec, rec, f1, _ = evaluate_model(
            val_fold, val_fold[target], features, scaler, weights)
        accuracies.append(acc)
        precisions.append(prec)
        recalls.append(rec)
        f1s.append(f1)

    avg_acc = np.mean(accuracies)
    avg_prec = np.mean(precisions)
    avg_rec = np.mean(recalls)
    avg_f1 = np.mean(f1s)

    print("Cross-Validation Results:")
    print(f"Average Accuracy:  {avg_acc:.3f}")
    print(f"Average Precision: {avg_prec:.3f}")
    print(f"Average Recall:    {avg_rec:.3f}")
    print(f"Average F1 Score:  {avg_f1:.3f}")

    return avg_acc, avg_prec, avg_rec, avg_f1


def grid_search_cv_logistic_regression(data, features, target, param_grid, n_splits=5, random_state=42):
    """
    Realiza grid search utilizando K-Fold CV para encontrar a melhor combinação
    de hiperparâmetros com base no F1 Score.

    param_grid: dicionário com listas de valores para cada hiperparâmetro.
                Ex: {'learning_rate': [0.001, 0.005], 'num_iterations': [1500, 2000],
                     'batch_size': [10, 20], 'lambda_reg': [0.001, 0.01]}

    Retorna:
      - best_params (dict): combinação com o melhor F1 Score médio.
      - best_f1 (float): melhor F1 Score médio.
    """
    best_f1 = -np.inf
    best_params = None

    for lr, num_iter, bs, lam in product(param_grid['learning_rate'],
                                         param_grid['num_iterations'],
                                         param_grid['batch_size'],
                                         param_grid['lambda_reg']):
        params = {
            'learning_rate': lr,
            'num_iterations': num_iter,
            'batch_size': bs,
            'lambda_reg': lam
        }
        print("Testando parâmetros:", params)
        _, _, _, avg_f1 = cross_train_model(
            data, features, target, params, n_splits=n_splits, random_state=random_state)

        if avg_f1 > best_f1:
            best_f1 = avg_f1
            best_params = params
            print(">>> Nova melhor combinação: {} com F1 médio = {:.3f}".format(
                best_params, best_f1))

    print("\nMelhores hiperparâmetros encontrados:")
    print(best_params)
    print("Melhor F1 Score médio: {:.3f}".format(best_f1))
    return best_params, best_f1


def make_predictions(data, features, scaler, weights):
    """
    Realiza previsões utilizando os pesos treinados.
    Se a coluna 'NOME' não estiver presente, utiliza "Sem Nome" como placeholder.
    (Esta função é utilizada para dados internos, mas para externos, veja external_predict.)
    """
    if 'NOME' in data.columns:
        names = data['NOME']
    else:
        names = pd.Series(["Sem Nome"] * data.shape[0])

    X = data[features].values
    X_scaled = scaler.transform(X)
    intercept = np.ones((X_scaled.shape[0], 1))
    X_scaled_intercept = np.hstack((intercept, X_scaled))
    probabilities = sigmoid(np.dot(X_scaled_intercept, weights))

    predictions = pd.DataFrame({
        'CPF': names,  # Aqui pode ser ajustado, mas essa função é para dados internos
        'Score (1 - Probabilidade)*1000': (1 - probabilities) * 1000
    })
    return predictions


def classify_score(score):
    if score >= 650:
        return "Aprovado"
    elif score >= 450:
        return "Colateral"
    else:
        return "Reprovado"


def external_predict(external_file_path, features, scaler, weights):
    """
    Carrega uma planilha externa (Excel) e realiza previsões utilizando o modelo final.
    A saída incluirá a coluna 'CPF', o score calculado e uma coluna 'resultado'
    que classifica o score:
      - Score >= 650: "Aprovado"
      - Score entre 450 e 650: "Colateral"
      - Score < 450: "Reprovado"

    Parâmetros:
      - external_file_path: caminho do arquivo Excel externo.
      - features: lista de features que o modelo espera.
      - scaler: objeto StandardScaler treinado no modelo.
      - weights: vetor de pesos treinados.

    Retorna um DataFrame com a coluna 'CPF', 'Score (1 - Probabilidade)*1000' e 'resultado'.
    """
    # Carrega os dados da planilha externa
    external_data = pd.read_excel(external_file_path)

    # Verifica se a coluna 'CPF' existe; caso contrário, cria um placeholder
    if 'CPF' in external_data.columns:
        cpf = external_data['CPF']
    else:
        cpf = pd.Series(["Sem CPF"] * len(external_data))

    # Converte as colunas de features para numérico
    for col in features:
        external_data[col] = pd.to_numeric(external_data[col], errors='coerce')
    external_data = external_data.dropna(subset=features)

    # Se 'CPF' ainda existir após remoção, usa ela; caso contrário, cria o placeholder
    if 'CPF' in external_data.columns:
        cpf = external_data['CPF']
    else:
        cpf = pd.Series(["Sem CPF"] * len(external_data))

    # Realiza as previsões sem incluir a coluna 'NOME'
    X = external_data[features].values
    X_scaled = scaler.transform(X)
    intercept = np.ones((X_scaled.shape[0], 1))
    X_scaled_intercept = np.hstack((intercept, X_scaled))
    probabilities = sigmoid(np.dot(X_scaled_intercept, weights))
    score_values = (1 - probabilities) * 1000

    # Cria o DataFrame de previsões com a coluna 'resultado'
    predictions = pd.DataFrame({
        'CPF': cpf.values,
        'Score (1 - Probabilidade)*1000': score_values
    })
    predictions["resultado"] = predictions["Score (1 - Probabilidade)*1000"].apply(
        classify_score)
    return predictions


def remove_columns(data, columns):
    for column in columns:
        if column in data.columns:
            data = data.drop(columns=[column])
    return data


def advanced_risk_analysis_service():
    # Carrega os dados de treinamento da planilha THE_INPUT_ML.xlsx
    advanced_inquiry_service = AdvancedInquiryService()

    data = advanced_inquiry_service.model_to_dataframe()

    # Removemos apenas a coluna 'NOME' do conjunto de treinamento, mas mantemos 'CPF'
    data = remove_columns(data, [RiskAnalysisTraininingColumns.NOME.value])

    # Define o target e as features.
    # As features serão todas as colunas, exceto o target 'REPROVADO' e 'CPF'
    target = RiskAnalysisTraininingColumns.REPROVADO.value
    removed_columns = [
        target,
        RiskAnalysisTraininingColumns.CPF.value,
        RiskAnalysisTraininingColumns.CREATED_AT.value,
        RiskAnalysisTraininingColumns.UPDATED_AT.value
    ]

    features = [col for col in data.columns if col not in removed_columns]

    # Converte as features para numérico e separa linhas com valores inválidos
    # for col in features:
    #     data[col] = pd.to_numeric(data[col], errors='coerce')

    # Se houver linhas com dados inválidos (por exemplo, valores "{}"), salve-as em um arquivo separado
    invalid_rows = data[data[features].isna().any(axis=1)]
    if not invalid_rows.empty:
        invalid_rows.to_excel("invalid_rows.xlsx", index=False)
        print(f"{len(invalid_rows)} linhas removidas por conter valores inválidos foram salvas em 'routes/excel/invalid_rows.xlsx'.")

    # Remove as linhas inválidas
    data = data.dropna(subset=features)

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
    best_params = {'learning_rate': 0.001,
                   'num_iterations': 1500, 'batch_size': 50, 'lambda_reg': 0.1}
    print("Usando os parâmetros fixos:")
    print(best_params)

    # Divide os dados em treino e teste (para avaliação final)
    X_train, X_test, y_train, y_test = train_test_split(
        data, data[target], test_size=0.2, random_state=42)

    # Para treinamento, removemos a coluna 'CPF' (pois não é uma feature) do conjunto de treino
    train_data = X_train.drop(columns=['cpf'])
    # Aplica SMOTE para balancear o conjunto de treino
    smote = SMOTE(random_state=42)
    X_train_res, y_train_res = smote.fit_resample(train_data, y_train)
    train_data_balanced = pd.DataFrame(X_train_res, columns=features)
    train_data_balanced[target] = y_train_res

    # Treina o modelo final com os parâmetros fixos
    weights, scaler = train_logistic_regression(
        train_data_balanced, features, target,
        learning_rate=best_params["learning_rate"],
        num_iterations=best_params["num_iterations"],
        batch_size=best_params["batch_size"],
        lambda_reg=best_params["lambda_reg"],
        random_state=42
    )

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

    # Exemplo de utilização da função external_predict:
    # Suponha que você tenha uma planilha externa com os dados em './routes/excel/external_data.xlsx'
    # external_file_path = 'external_data.xlsx'
    # external_predictions = external_predict(
    #     external_file_path, features, scaler, weights)
    # print("\nExemplo de Previsões para Dados Externos (com CPF):")
    # print(external_predictions.head())

    return best_params, predictions  # , external_predictions
