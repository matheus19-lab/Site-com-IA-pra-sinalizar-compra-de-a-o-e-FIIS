# Site com IA para Sinalizar Compra de Ações e FIIs

Este projeto é composto por um backend em Python (Flask) e um frontend simples, com o objetivo de analisar ações e FIIs, fornecendo sinais de compra utilizando inteligência artificial e análise de sentimento de notícias.

## Estrutura do Projeto

```
backend/
  app.py
  config.py
  requirements.txt
  start.bat
  start.sh
  database/
  routes/
  services/
frontend/
  index.html
```

## Como rodar o projeto

### Backend
1. Crie e ative um ambiente virtual Python (recomendado):
   ```bash
   cd backend
   python -m venv venv
   venv\Scripts\activate  # Windows
   # ou
   source venv/bin/activate  # Linux/Mac
   ```
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Inicie o backend:
   ```bash
   python app.py
   # ou use start.bat/start.sh
   ```

### Frontend
Abra o arquivo `frontend/index.html` no navegador.

## Funcionalidades
- Consulta de ações e FIIs
- Análise de sentimento de notícias
- Sinalização de oportunidades de compra

## Observações
- O projeto está em desenvolvimento.
- Não suba a pasta `venv` para o repositório (adicione um `.gitignore`).

## Licença
Este projeto está sob a licença MIT.
