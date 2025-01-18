EMAIL_TEMPLATE = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Bem vindo</title>
    </head>
    <body>
        <h1>Bem vindo, espero que esteja bem!</h1>
        <p>Obrigado por se registrar no Invest Money. Seus credenciais de acesso são:</p>
        <p><strong>Username:</strong> {username}</p>
        <p><strong>Password:</strong> {password}</p>
        <p>Caso voce tenha alguma duvida, por favor, entre em contato conosco.</p>
        <footer>
            <p>Obrigado,</p>
            <p>Equipe Investmoney</p>
        </footer>
    </body>
    </html>
"""