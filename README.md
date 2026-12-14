<<<<<<< HEAD
# SLC1.1 — Plataforma de Streaming

Plataforma de streaming sob demanda desenvolvida em Django, construída como uma evolução arquitetural da versão anterior do SLC. O projeto foi reestruturado para lidar com uploads de arquivos pesados, processamento assíncrono de mídia, entrega adaptativa em HLS, assinaturas VIP e recomendações assistidas por IA.


## Principais Funcionalidades

- **Upload Multipart Direto para Storage S3/MinIO:** Envio de vídeos em partes diretamente do navegador usando presigned URLs com FilePond, evitando sobrecarga de memória no servidor web.
- **Processamento Assíncrono de Vídeo (HLS & Sprites):** Pipeline em background com Celery e FFmpeg que converte vídeos para HLS multi-resolução (`1080p`, `720p`, `480p`), calcula duração automaticamente e gera sprites + arquivo `.vtt` para pré-visualização na barra de progresso.
- **Streaming e Controle de Acesso:** Reprodução via Video.js com suporte a HLS e *HTTP Range Requests*, restrita a usuários com permissão **VIP** ou **Beta Tester**.
- **Assinaturas e Pagamentos com Stripe:** Fluxo de checkout integrado ao Stripe e webhook para atualização automática do status VIP do usuário após confirmação do pagamento.
- **Autenticação Completa:** Cadastro, login por e-mail, verificação por código e autenticação social (Google) via `django-allauth`, utilizando modelo de     
   usuário customizado (`CustomUser`).
- **Assistente Virtual de Cinema (IA):** Chat especializado em filmes e séries integrado à API da OpenAI via endpoints REST.
- **API REST Modular:** Rotas organizadas com `django-ninja` para streaming, uploads multipart, webhooks de pagamento e chat com IA.

---

## Tecnologias Utilizadas

- **Backend:** Python 3.13, Django 6, Django Ninja, Celery
- **Banco de Dados & Fila:** PostgreSQL 18, Redis 7
- **Storage & Mídia:** S3 / MinIO (`django-storages`, `boto3`), FFmpeg, Pillow
- **Autenticação & E-mail:** `django-allauth` (Social Account & MFA), `django-anymail` (Brevo) / Mailpit (dev)
- **Pagamentos & IA:** Stripe SDK, OpenAI SDK
- **Frontend:** Django Templates, Tailwind CSS v4, Video.js, FilePond
- **Infraestrutura:** Docker, Docker Compose, Gunicorn, WhiteNoise, `uv`

---

## Arquitetura do Pipeline de Mídia

```text
[Admin / FilePond]
       │  1. Solicita presigned URLs (/api/upload/initialize)
       ▼
[Django Ninja API] ──► Gera partes S3/MinIO
       │
       │  2. Upload direto dos chunks para o bucket + finalização
       ▼
[Storage S3 / MinIO]
       │
       │  3. Signal post_save dispara tasks no Redis
       ▼
[Celery Worker + FFmpeg]
       ├──► Calcula duração do vídeo
       ├──► Transcodifica para HLS (master.m3u8 + segmentos .ts)
       └──► Gera sprite sheet (.jpg) e thumbnails.vtt
```

---

## Como Rodar Localmente

### Pré-requisitos

- Python 3.13+ e [`uv`](https://docs.astral.sh/uv/) (ou `pip`)
- Docker e Docker Compose
- `ffmpeg` e `ffprobe` instalados no ambiente (caso rode o worker fora do container)
- Bucket S3 ou instância local do MinIO configurada

### Passo a passo

1. **Clone o repositório:**
   ```bash
   git clone <url-do-seu-repositorio>
   cd slc
   ```

2. **Configure as variáveis de ambiente:**
   Crie um arquivo `.env` na raiz do projeto com base na tabela de variáveis abaixo.

3. **Suba os serviços de infraestrutura (PostgreSQL, Redis e Mailpit):**
   ```bash
   docker-compose up -d
   ```

4. **Instale as dependências e aplique as migrations:**
   ```bash
   uv sync
   uv run python manage.py migrate
   ```

5. **Compile o CSS do Tailwind (opcional para desenvolvimento):**
   ```bash
   npm install
   npm run build
   ```

6. **Inicie o servidor Django e o worker do Celery:**
   ```bash
   # Terminal 1 — Servidor web
   uv run python manage.py runserver

   # Terminal 2 — Worker Celery
   uv run celery -A core worker -l info
   ```

---

## Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto com as seguintes chaves:

| Variável | Descrição | Exemplo |
| :--- | :--- | :--- |
| `DEBUG` | Ativa modo de desenvolvimento (`True` ou `False`) | `True` |
| `POSTGRES_NAME` | Nome do banco PostgreSQL | `slc_db` |
| `POSTGRES_USER` | Usuário do PostgreSQL | `postgres` |
| `POSTGRES_PASSWORD` | Senha do PostgreSQL | `postgres` |
| `POSTGRES_HOST` | Host do banco | `localhost` |
| `POSTGRES_PORT` | Porta do banco | `5433` |
| `CELERY_BROKER_URL` | URL do Redis para o Celery | `redis://localhost:6380/0` |
| `DJANGO_AWS_ACCESS_KEY_ID` | Chave de acesso S3/MinIO | `minioadmin` |
| `DJANGO_AWS_SECRET_ACCESS_KEY` | Chave secreta S3/MinIO | `minioadmin` |
| `DJANGO_AWS_STORAGE_BUCKET_NAME` | Nome do bucket de mídia | `slc-media` |
| `DJANGO_AWS_S3_ENDPOINT_URL` | Endpoint do S3 ou MinIO local | `http://localhost:9000` |
| `DJANGO_AWS_S3_REGION_NAME` | Região do bucket (opcional no MinIO) | `us-east-1` |
| `KEY_PUBLIC_STRIPE` | Chave pública do Stripe | `pk_test_...` |
| `KEY_SECRET_STRIPE` | Chave secreta do Stripe | `sk_test_...` |
| `ENDPOINT_SECRET` | Segredo do webhook do Stripe | `whsec_...` |
| `SECRET_KEY_OPENIA` | Chave de API da OpenAI | `sk-...` |
| `BREVO_API_KEY` | Chave de API da Brevo (produção) | `xkeysib-...` |

---

## Status do Projeto

- [x] Autenticação customizada com `django-allauth` e login social
- [x] Upload multipart direto para S3/MinIO com FilePond
- [x] Pipeline assíncrono de transcodificação HLS e geração de sprites
- [x] Checkout e webhook de assinatura VIP com Stripe
- [x] Chat assistente de cinema e séries com OpenAI
- [x] Finalização do módulo de séries (views, rotas e templates)
- [ ] Bateria completa de testes automatizados e de integração
=======
# slc1.1
Plataforma de streaming sob demanda desenvolvida em Django, construída como uma evolução arquitetural da versão anterior do SLC. O projeto foi reestruturado para lidar com uploads de arquivos pesados, processamento assíncrono de mídia, entrega adaptativa em HLS, assinaturas VIP e recomendações assistidas por IA. leia mais sobre no README.mb
>>>>>>> a813749e0643877dc9950680a8a9aacb959078da
