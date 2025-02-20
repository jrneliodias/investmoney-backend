import numpy as np
import pandas as pd
from itertools import product
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import KFold, train_test_split
from imblearn.over_sampling import SMOTE
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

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
    Retorna as métricas: acurácia, precisão, recall, F1 Score e matriz de confusão.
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
        'Nome': names,
        'Score (1 - Probabilidade)*1000': (1 - probabilities) * 1000
    })
    return predictions

# Função para prever planilhas externas (que não fazem parte do treinamento)


def external_predict(external_file_path, features, scaler, weights):
    """
    Carrega uma planilha externa (Excel) e realiza previsões utilizando o modelo final.

    Parâmetros:
      - external_file_path: caminho do arquivo Excel externo.
      - features: lista de features que o modelo espera.
      - scaler: objeto StandardScaler treinado no modelo.
      - weights: vetor de pesos treinados.

    Retorna um DataFrame com as previsões.
    """
    # Carrega os dados da planilha externa
    external_data = pd.read_excel(external_file_path)

    # (Opcional) Se desejar manter uma coluna com o nome, ela pode ser utilizada; caso contrário, será usado placeholder.
    # Removemos colunas irrelevantes, se houver, por exemplo, 'CPF' (e opcionalmente 'NOME' se não desejarmos)
    for col in ['CPF']:
        if col in external_data.columns:
            external_data = external_data.drop(columns=col)

    # Assegura que as colunas de features estão presentes e converte para numérico
    for col in features:
        external_data[col] = pd.to_numeric(external_data[col], errors='coerce')
    external_data = external_data.dropna(subset=features)

    # Realiza as previsões usando a função make_predictions
    predictions = make_predictions(external_data, features, scaler, weights)
    return predictions


def main():
    # Carrega os dados da planilha THE_INPUT_ML.xlsx (dados de treinamento)
    file_path = './routes/excel/THE_INPUT_ML.xlsx'
    data = pd.read_excel(file_path)

    # Remove colunas irrelevantes (ex.: NOME e CPF)
    for col in ['NOME', 'CPF']:
        if col in data.columns:
            data = data.drop(columns=col)

    # Define o target e as features (todas as colunas, exceto o target 'REPROVADO')
    target = 'REPROVADO'
    features = [col for col in data.columns if col != target]

    # Converte as features para numérico e remove linhas com problemas
    for col in features:
        data[col] = pd.to_numeric(data[col], errors='coerce')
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
        data[features], data[target], test_size=0.2, random_state=42)

    # Aplica SMOTE para balancear o conjunto de treino
    smote = SMOTE(random_state=42)
    X_train_res, y_train_res = smote.fit_resample(X_train, y_train)
    train_data = pd.DataFrame(X_train_res, columns=features)
    train_data[target] = y_train_res

    # Treina o modelo final com os parâmetros fixos
    weights, scaler = train_logistic_regression(
        train_data, features, target,
        learning_rate=best_params["learning_rate"],
        num_iterations=best_params["num_iterations"],
        batch_size=best_params["batch_size"],
        lambda_reg=best_params["lambda_reg"],
        random_state=42
    )

    print("\nPesos Treinados (Modelo Final):")
    for i, feature in enumerate(['Intercept'] + features):
        print(f"Peso para {feature}: {weights[i]}")

    # Realiza previsões no conjunto de teste (para avaliação interna)
    predictions = make_predictions(X_test, features, scaler, weights)
    print("\nExemplo de Previsões (Conjunto de Teste):")
    print(predictions.head())

    # Avalia o modelo final no conjunto de teste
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
    # Supondo que você tenha uma planilha externa no caminho './routes/excel/external_data.xlsx'
    external_file_path = './routes/excel/external_data.xlsx'
    external_predictions = external_predict(
        external_file_path, features, scaler, weights)
    print("\nExemplo de Previsões para Dados Externos:")
    print(external_predictions.head())

    return best_params, predictions, external_predictions

# if _name_ == '_main_':
    # best_params, internal_preds, external_preds = main()
