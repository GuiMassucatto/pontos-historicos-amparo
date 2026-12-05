![Banner](app/static/img/banner-pontos-historicos-amparo.jpg)

<h1 align="left">
  <img src="app/static/img/icon-pontos-historicos-amparo.jpg" width="45px">
  Sistema de Gerenciamento e Divulgação de Pontos Históricos de Amparo
</h1>

Sistema web para gerenciamento e divulgação de patrimônios históricos por meio de QR Codes.

---

## 📘 Descrição  
O Sistema de Gerenciamento e Divulgação de Pontos Históricos de Amparo é uma aplicação web desenvolvida para facilitar o acesso a informações históricas e culturais de diferentes locais do município de Amparo, São Paulo.

Por meio de QR Codes instalados nos pontos históricos, visitantes podem acessar páginas públicas com informações sobre cada local, incluindo textos históricos, imagens, vídeos, áudios, entrevistas, curiosidades e referências bibliográficas.

A aplicação também possui um painel administrativo que permite o gerenciamento dos pontos históricos e de seus respectivos conteúdos, mídias e fontes bibliográficas, sem a necessidade de conhecimentos técnicos em programação.

---

## 🎯 Objetivo do Projeto  
Este projeto foi desenvolvido como parte da disciplina de Algoritmos e Programação de Computadores II, com o objetivo de desenvolver uma plataforma digital para centralizar, organizar e disponibilizar informações sobre os pontos históricos de Amparo, utilizando QR Codes como meio de acesso rápido ao conteúdo.

A proposta busca aproximar visitantes da história do município, tornando a experiência de conhecer os patrimônios históricos mais interativa, acessível e informativa.
Além disso, o sistema permite que responsáveis pelo projeto atualizem as informações disponibilizadas ao público de maneira simples e centralizada.

Durante o desenvolvimento, foram aplicados conceitos relacionados a:

- Desenvolvimento de aplicações web.
- Engenharia de Software e levantamento de requisitos.
- Arquitetura cliente-servidor.
- Desenvolvimento backend com Python e Flask.
- Integração com banco de dados relacional.
- Armazenamento e gerenciamento de arquivos na nuvem.
- Autenticação e segurança de aplicações web.
- Versionamento com Git e GitHub.
- Implantação de aplicações em ambientes de produção.

---

## 🏆 Funcionalidades  
🔐 Painel Administrativo
- Autenticação de administrador.
- Acesso protegido às funcionalidades administrativas.
- Cadastro de pontos históricos.
- Edição de informações dos pontos históricos.
- Exclusão lógica de pontos históricos.
- Restauração de pontos históricos excluídos.
- Exclusão permanente de pontos históricos.
- Acesso direto à página pública de cada ponto.

<br>

📝 Gerenciamento de Conteúdos
- Cadastro de diferentes tipos de conteúdo:
  - Títulos.
  - Subtítulos.
  - Textos históricos.
  - Entrevistas.
  - Curiosidades.
- Edição e exclusão de conteúdos.
- Definição da ordem de exibição dos blocos.

<br>

🖼️ Gerenciamento de Mídias
- Upload de imagens, vídeos e áudios.
- Armazenamento de arquivos no Supabase Storage.
- Visualização de prévias das mídias.
- Cadastro e edição de legendas.
- Reorganização da ordem de exibição.
- Exclusão de mídias.

<br>

📚 Fontes Bibliográficas
- Cadastro de referências bibliográficas.
- Associação de fontes aos respectivos pontos históricos.
- Registro de endereços eletrônicos para consulta.
- Edição e exclusão de referências.

<br>

📱 QR Codes e Páginas Públicas
- Geração de QR Codes individuais para cada ponto histórico.
- Download e impressão dos códigos.
- Acesso público às páginas sem necessidade de autenticação.
- URLs estáveis, que permanecem válidas mesmo após alterações nas informações do ponto.
- Exibição integrada de textos, imagens, vídeos, áudios e referências bibliográficas.
- Interface responsiva para computadores, tablets e dispositivos móveis.

---

## 🛡️ Segurança
O sistema conta com mecanismos de segurança implementados para proteger o acesso administrativo e o tratamento das informações.

Entre as medidas adotadas estão:
- Autenticação administrativa com armazenamento de senhas utilizando hash.
- Proteção de formulários contra ataques CSRF.
- Controle de tentativas de autenticação com Flask-Limiter.
- Validação de dados no backend.
- Validação de tipos e formatos de arquivos enviados.
- Utilização de variáveis de ambiente para armazenar credenciais e configurações sensíveis.
- Proteção de cookies de sessão com configurações de segurança.
- Desativação do modo de depuração no ambiente de produção.
- Cabeçalhos HTTP adicionais de segurança.

---

## 🏗️ Arquitetura do Sistema
A aplicação utiliza uma arquitetura baseada no modelo cliente-servidor, com renderização das páginas no servidor por meio do Flask e integração com serviços externos para persistência e armazenamento de arquivos.

### Componentes da arquitetura
- Frontend: HTML, CSS, JavaScript e templates Jinja2.
- Backend: Python com Flask.
- Banco de Dados: PostgreSQL disponibilizado pelo Supabase.
- ORM: SQLAlchemy.
- Armazenamento de Mídias: Supabase Storage.
- Hospedagem: Render.
- Versionamento: Git e GitHub.

### Fluxo de funcionamento
1. O visitante realiza a leitura do QR Code instalado no ponto histórico.
2. O navegador acessa a URL pública correspondente.
3. O servidor Flask consulta as informações armazenadas no PostgreSQL.
4. As mídias são disponibilizadas por meio do Supabase Storage.
5. O conteúdo é apresentado ao visitante em uma página responsiva.

No fluxo administrativo, o responsável realiza a autenticação no painel, gerencia as informações e publica as alterações, que ficam disponíveis nas páginas públicas.

---

## 📂 Estrutura de Pastas
```text
pontos-historicos-amparo/
├── app/                  -> Aplicação Flask
│   ├── templates/        -> Templates HTML
│   ├── static/           -> Arquivos estáticos (CSS, JS e imagens)
│   ├── __init__.py       -> Inicialização da aplicação
│   ├── models.py         -> Modelos do banco de dados
│   └── storage.py        -> Integração com Supabase Storage
├── migrations/           -> Migrações do banco de dados
├── .env.example          -> Modelo de variáveis de ambiente
├── .gitignore            -> Arquivos ignorados pelo Git
├── criar_admin.py        -> Script de criação do administrador
├── requirements.txt      -> Dependências do projeto
├── run.py                -> Ponto de entrada da aplicação
└── README.md             -> Documentação do projeto
```

---

## 💻 Tecnologias Utilizadas  
- **Python** → Linguagem principal do backend.
- **Flask** → Framework para desenvolvimento da aplicação web.
- **Jinja2** → Renderização de páginas HTML no servidor.
- **HTML5** → Estruturação das páginas.
- **CSS3** → Estilização e responsividade.
- **JavaScript** → Interatividade das interfaces.
- **PostgreSQL** → Banco de dados relacional.
- **Supabase** → Serviço de banco de dados e armazenamento de mídias.
- **SQLAlchemy** → Mapeamento objeto-relacional (ORM).
- **Flask-Migrate / Alembic** → Gerenciamento de migrações do banco de dados.
- **Flask-WTF / CSRFProtect** → Proteção de formulários contra CSRF.
- **Flask-Limiter** → Controle de tentativas e limitação de requisições.
- **Gunicorn** → Servidor WSGI utilizado em produção.
- **Git** → Controle de versionamento.
- **GitHub** → Hospedagem do repositório.
- **Render** → Hospedagem da aplicação web.
- **Markdown** → Documentação do projeto.

---

## 🚀 Como Executar
Pré-requisitos:
- Python instalado.
- Git instalado.
- Conta e projeto configurados no Supabase.
- Acesso às credenciais de conexão do banco de dados e do Storage.

1. Clone o repositório:
```bash
git clone https://github.com/GuiMassucatto/pontos-historicos-amparo.git
```

2. Entre na pasta do projeto:
```bash
cd pontos-historicos-amparo/
```

3. Crie e ative um ambiente virutal:

Windows:
```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux/macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

5. Configure as variáveis de ambiente:

Crie um arquivo .env na raiz do projeto, utilizando .env.example como referência.

Preencha as variáveis com as credenciais correspondentes ao seu projeto Supabase:
```bash
DATABASE_URL=sua_url_de_conexao
SECRET_KEY=sua_chave_secreta
SUPABASE_URL=sua_url_supabase
SUPABASE_SERVICE_ROLE_KEY=sua_chave_de_servico
APP_ENV=development
```

6. Configure o banco de dados:

Execute as migrações necessárias para preparar a estrutura do banco de dados:
```bash
flask db upgrade
```

7. Crie o administrador:

Execute o script responsável pela criação do usuário administrador:
```bash
python criar_admin.py
```

O script solicitará as informações necessárias para cadastrar o administrador.

8. Execute a aplicação
```bash
python run.py
```

Acesse a aplicação pelo navegador no endereço:
```bash
http://127.0.0.1:5000
```

---

## ☁️ Implantação
A aplicação está hospedada na plataforma Render, com integração ao repositório GitHub.
O Supabase é utilizado como serviço externo para disponibilização do banco de dados PostgreSQL e armazenamento das mídias.

Acesse a aplicação:

https://pontos-historicos-amparo.onrender.com

A implantação utiliza o servidor Gunicorn para executar a aplicação Flask em ambiente de produção.
As configurações e credenciais são disponibilizadas por meio das variáveis de ambiente da plataforma de hospedagem.

---

## 🧪 Testes e Validação
Após o desenvolvimento, foram realizados testes funcionais e verificações de segurança para validar o comportamento da aplicação.

Entre os cenários avaliados estão:
- Autenticação e proteção das rotas administrativas.
- Cadastro, edição, exclusão e restauração de pontos históricos.
- Validação de dados enviados ao servidor.
- Gerenciamento de conteúdos e fontes bibliográficas.
- Upload, visualização, ordenação e exclusão de mídias.
- Integração com o Supabase Storage.
- Acesso público às páginas históricas.
- Geração e leitura de QR Codes.
- Persistência das URLs após alterações nos pontos históricos.
- Responsividade das interfaces.
- Proteção CSRF e validação de requisições.

Os testes foram realizados tanto no ambiente local quanto após a implantação da aplicação.

---

## 🎥 Vídeos de Demonstração

### 📽️ Apresentação do Sistema Funcionando

[video-sistema-funcionando.mp4](https://github.com/user-attachments/assets/a99b2271-af42-4549-900a-84a1b24313d1)

O vídeo apresenta uma demonstração prática da aplicação, incluindo o painel administrativo, gerenciamento dos pontos históricos, cadastro de conteúdos e mídias, geração de QR Codes e acesso às páginas públicas.

### 📽️ Apresentação do QR Code Funcionando

[video-qrcode-funcionando.mp4](https://github.com/user-attachments/assets/3218ed24-4b21-40bb-808d-1abd9677a741)

O vídeo apresenta uma demonstração prática do uso do QR Code para acessar as informações de um ponto histórico cadastrado, além de evidenciar o funcionamento do sistema em aparelhos de diversos tamanhos.

---

## 🤖 Uso de IA
Este projeto contou com o auxílio de Inteligência Artificial Generativa em etapas específicas do desenvolvimento.

A IA foi utilizada como ferramenta de apoio para:
- Engenharia de Software: apoio à organização e especificação de requisitos, casos de uso e modelos do sistema.
- Desenvolvimento: esclarecimento de conceitos relacionados ao Flask, Python, SQLAlchemy e integração com serviços externos.
- Estilização: orientação sobre como deixar as páginas mais bonitas e geração da identidade visual do projeto.
- Banco de Dados: apoio à compreensão e estruturação dos modelos relacionais.
- Segurança: identificação de possíveis vulnerabilidades e sugestões de melhorias.
- Depuração: auxílio na interpretação de erros e investigação de problemas durante o desenvolvimento.
- Documentação: organização e aprimoramento do README e dos materiais de apresentação.
- Implantação: orientação na preparação do ambiente de produção e configuração da hospedagem.

A Inteligência Artificial foi utilizada como ferramenta auxiliar. As decisões de implementação, execução dos procedimentos, testes e validação do sistema foram conduzidos pelo desenvolvedor, que também realizou a análise e aplicação das sugestões pertinentes.

---

## 👥 Integrantes e Responsabilidades
- Guilherme Stafocher Massucatto (RA: 322151)
  
  - Desenvolvimento e implementação da aplicação.
  - Levantamento e especificação de requisitos.
  - Modelagem do banco de dados.
  - Desenvolvimento backend e frontend.
  - Integração com Supabase.
  - Implementação das funcionalidades administrativas e públicas.
  - Implementação de mecanismos de segurança.
  - Versionamento e implantação da aplicação.
   
- Matheus Del Fiol Moretti (RA: 312393)
  
  - Criação dos protótipos web.
  - Criação dos protótipos mobile.
  - Verificação e validação do sistema.
  - Testes e validações em ambiente local.
  - Teste e validações em ambiente implantado.

---

## 📄 Considerações Finais

O projeto busca contribuir para a valorização e preservação da memória histórica de Amparo, utilizando recursos tecnológicos para facilitar o acesso às informações culturais do município.

A plataforma permite centralizar o gerenciamento dos pontos históricos e disponibilizar seus conteúdos de maneira acessível, interativa e organizada, aproximando a população e os visitantes da história local.
