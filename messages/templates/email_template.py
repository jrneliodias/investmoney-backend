EMAIL_TEMPLATE = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Bem vindo</title>
        <style>
            .logo {{
                display: block;
                margin: 10px auto;
                width: auto;
                height: 90px;
            }}
            .content {{
                margin: 0 auto;
                max-width: 600px;

            }}
            .credentials {{
              border: 1px solid  #e0e0e0;;
              border-radius: 0.5rem;
              padding: 0.75rem;
            }}
            h1 {{
              margin:0 auto;
            }}
        </style>
    </head>
    <body>
        <main class="content">
            
            <div class="content">
                <h1>Bem-vindo a Investmoney!</h1>
                <p>Obrigado por se registrar no Investmoney. Seus credenciais de acesso são:</p>
                <div class="credentials">
                  <p><strong>Username:</strong> {username}</p>
                  <p><strong>Password:</strong> {password}</p>
                </div>
                <p>Agora, você já consegue acessar nosso aplicativo com essas credenciais e continuar seu processo de cadastro.</p>
                <footer>
                  <p>Obrigado,</p>
                  <p>Equipe Investmoney SA</p>
                </footer>
            </div>
            <div class="content">
              <img src="{logo_url}" alt="Logo" class="logo">
          </div>            
        </main>
    </body>
    </html>
"""