# Cofre de Senhas

## Requisitos

- Python 3.9 ou superior
- XAMPP com o módulo MySQL em execução
- Bibliotecas do arquivo `requirements.txt`

## Configurar o banco de dados

1. Abra o painel do XAMPP e inicie o módulo **MySQL**.
2. Acesse o phpMyAdmin pelo navegador (`http://localhost/phpmyadmin`).
3. Abra a opção **Importar**.
4. Selecione o arquivo `database.sql`, localizado na pasta do projeto.
5. Execute a importação. O arquivo cria o banco `cofre_de_senhas` e as tabelas necessárias.

O arquivo `database.sql` contém a estrutura do banco. O arquivo `database.py` permanece no projeto porque é responsável pela conexão e pelas operações de cadastro, consulta, edição e exclusão utilizadas pela aplicação. Ele não cria mais o banco nem as tabelas automaticamente.

Se o MySQL utilizar usuário ou senha diferentes do padrão do XAMPP (`root` sem senha), configure as variáveis de ambiente `DB_USER` e `DB_PASSWORD` antes de executar o programa. Também é possível configurar `DB_HOST`, `DB_PORT` e `DB_NAME`.

## Instalação

```bash
pip install -r requirements.txt
```

## Executar

Na pasta `password_manager`, execute:

```bash
streamlit run main.py
```
