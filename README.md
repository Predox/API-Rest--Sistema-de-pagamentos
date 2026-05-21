# Sistema de Pagamentos

API REST acadêmica para manutenção e otimização de um sistema de vendas, com cadastro de clientes, produtos, condições de pagamento, preços por cliente, vendas, itens vendidos, histórico de preços, relatórios e notificações assíncronas de redução de preço.

## Tecnologias

- Python
- Django
- Django REST Framework
- SQLite
- Celery
- Redis
- drf-spectacular
- django-filter
- pytest e pytest-django

## Estrutura

```text
sistema_pagamentos/
    manage.py
    requirements.txt
    pytest.ini
    README.md
    config/
        __init__.py
        settings.py
        urls.py
        celery.py
        asgi.py
        wsgi.py
    core/
        __init__.py
        apps.py
        models.py
        serializers.py
        views.py
        urls.py
        admin.py
        filters.py
        signals.py
        tasks.py
        migrations/
            __init__.py
            0001_initial.py
        services/
            preco_service.py
            venda_service.py
            relatorio_service.py
        tests/
            __init__.py
            conftest.py
            test_clientes.py
            test_produtos.py
            test_precos.py
            test_vendas.py
            test_notificacoes.py
            test_relatorios.py
```

## Diagrama Entidade-Relacionamento

```mermaid
erDiagram
    CLIENTE ||--o{ PRECO_CLIENTE : possui
    CLIENTE ||--o{ VENDA : realiza
    CLIENTE ||--o{ NOTIFICACAO_PRECO : recebe
    PRODUTO ||--o{ PRECO_CLIENTE : possui
    PRODUTO ||--o{ ITEM_VENDA : vendido_em
    PRODUTO ||--o{ NOTIFICACAO_PRECO : gera
    CONDICAO_PAGAMENTO ||--o{ PRECO_CLIENTE : precifica
    CONDICAO_PAGAMENTO ||--o{ VENDA : usada_em
    PRECO_CLIENTE ||--o{ HISTORICO_PRECO_CLIENTE : altera
    VENDA ||--o{ ITEM_VENDA : contem
    ITEM_VENDA ||--o{ NOTIFICACAO_PRECO : referencia

    CLIENTE {
        bigint id PK
        string cnpj UK
        string razao_social
        string email
        boolean ativo
        datetime created_at
        datetime updated_at
    }

    PRODUTO {
        bigint id PK
        string sku UK
        string descricao
        boolean ativo
        datetime created_at
        datetime updated_at
    }

    CONDICAO_PAGAMENTO {
        bigint id PK
        string descricao
        int dias
        boolean ativo
        datetime created_at
        datetime updated_at
    }

    PRECO_CLIENTE {
        bigint id PK
        bigint cliente_id FK
        bigint produto_id FK
        bigint condicao_pagamento_id FK
        decimal preco
        date data_inicio
        date data_fim
        boolean ativo
        datetime created_at
        datetime updated_at
    }

    HISTORICO_PRECO_CLIENTE {
        bigint id PK
        bigint preco_cliente_id FK
        decimal preco_anterior
        decimal preco_novo
        datetime alterado_em
        text observacao
    }

    VENDA {
        bigint id PK
        bigint cliente_id FK
        bigint condicao_pagamento_id FK
        date data_venda
        decimal valor_total
        datetime created_at
        datetime updated_at
    }

    ITEM_VENDA {
        bigint id PK
        bigint venda_id FK
        bigint produto_id FK
        decimal quantidade
        decimal preco_unitario
        decimal subtotal
        datetime created_at
        datetime updated_at
    }

    NOTIFICACAO_PRECO {
        bigint id PK
        bigint cliente_id FK
        bigint produto_id FK
        bigint item_venda_id FK
        decimal preco_pago
        decimal preco_atual
        text mensagem
        string status
        datetime created_at
        datetime sent_at
    }
```

## Instalação

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

No Linux ou Mac:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Redis e Celery

Subir Redis via Docker:

```bash
docker run --name redis-sistema-pagamentos -p 6379:6379 -d redis
```

Worker Celery no Windows:

```powershell
celery -A config worker -l info -P solo
```

Worker Celery no Linux/Mac:

```bash
celery -A config worker -l info
```

## Documentação da API

- Schema OpenAPI: `http://127.0.0.1:8000/api/schema/`
- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- Interface operacional: `http://127.0.0.1:8000/painel/`

## Interface Operacional

O projeto possui uma interface simples servida pelo próprio Django em `/painel/`.
Ela representa a operação fictícia da empresa Aurora Trade e permite:

- cadastrar clientes;
- cadastrar produtos;
- cadastrar condições de pagamento;
- registrar vendas;
- aplicar redução de preço;
- acompanhar notificações geradas pelo Celery;
- consultar relatório do cliente;
- visualizar histórico de alterações de preço.

Para usar a interface completa, mantenha Redis, Celery e Django ativos:

```powershell
docker start redis-sistema-pagamentos
venv\Scripts\activate
celery -A config worker -l info -P solo
python manage.py runserver
```

O botão `Nova operação` cria um cenário comercial fictício com cliente, produto,
preço e venda. Depois, ao aplicar uma redução de preço, o sistema agenda a task
no Celery e a notificação aparece no painel.

## Endpoints Principais

Todos os CRUDs usam os métodos `GET`, `POST`, `GET /{id}/`, `PUT`, `PATCH` e `DELETE`, exceto notificações e histórico, que são somente leitura.

```text
/api/clientes/
/api/produtos/
/api/condicoes-pagamento/
/api/precos-clientes/
/api/historicos-precos/
/api/vendas/
/api/itens-venda/
/api/notificacoes/
/api/relatorios/vendas-cliente/?cnpj=12345678000190
/api/relatorios/vendas-cliente/?razao_social=Cliente
```

## Exemplos de Payloads

Cliente:

```json
{
  "cnpj": "12345678000190",
  "razao_social": "Cliente Exemplo LTDA",
  "email": "cliente@example.com",
  "ativo": true
}
```

Produto:

```json
{
  "sku": "SKU-001",
  "descricao": "Notebook Profissional",
  "ativo": true
}
```

Condição de pagamento:

```json
{
  "descricao": "30 dias",
  "dias": 30,
  "ativo": true
}
```

Preço por cliente:

```json
{
  "cliente": 1,
  "produto": 1,
  "condicao_pagamento": 1,
  "preco": "3500.00",
  "data_inicio": "2026-05-08",
  "data_fim": null,
  "ativo": true
}
```

Venda com itens:

```json
{
  "cliente": 1,
  "condicao_pagamento": 1,
  "data_venda": "2026-05-08",
  "itens": [
    {
      "produto": 1,
      "quantidade": "2.00",
      "preco_unitario": "3500.00"
    },
    {
      "produto": 2,
      "quantidade": "1.00",
      "preco_unitario": "150.00"
    }
  ]
}
```

Item de venda avulso:

```json
{
  "venda": 1,
  "produto": 1,
  "quantidade": "1.00",
  "preco_unitario": "3200.00"
}
```

Alteração de preço que pode gerar notificação:

```json
{
  "preco": "2999.00"
}
```

## Exemplo de Seed Manual via API

1. `POST /api/clientes/`

```json
{
  "cnpj": "12345678000190",
  "razao_social": "Cliente Exemplo LTDA",
  "email": "cliente@example.com",
  "ativo": true
}
```

2. `POST /api/produtos/` para dois produtos.

```json
{
  "sku": "NOTE-001",
  "descricao": "Notebook Profissional",
  "ativo": true
}
```

```json
{
  "sku": "MOUSE-001",
  "descricao": "Mouse Sem Fio",
  "ativo": true
}
```

3. `POST /api/condicoes-pagamento/`

```json
{
  "descricao": "30 dias",
  "dias": 30,
  "ativo": true
}
```

4. `POST /api/precos-clientes/`

```json
{
  "cliente": 1,
  "produto": 1,
  "condicao_pagamento": 1,
  "preco": "3500.00",
  "data_inicio": "2026-05-08",
  "ativo": true
}
```

5. `POST /api/vendas/`

```json
{
  "cliente": 1,
  "condicao_pagamento": 1,
  "data_venda": "2026-05-08",
  "itens": [
    {
      "produto": 1,
      "quantidade": "1.00",
      "preco_unitario": "3500.00"
    }
  ]
}
```

6. `PATCH /api/precos-clientes/1/`

```json
{
  "preco": "3000.00"
}
```

Com Redis e Celery ativos, a alteração dispara a verificação automaticamente e cria uma notificação em `/api/notificacoes/`.

## Regra de Notificação Assíncrona

Sempre que um `PrecoCliente` é criado ou atualizado, o signal `post_save` agenda a task `verificar_preco_menor_para_cliente` usando `transaction.on_commit`. Isso garante que a task só rode depois que a transação foi gravada no banco.

A task Celery:

- busca vendas anteriores do mesmo cliente e produto;
- compara `ItemVenda.preco_unitario` com o preço atual;
- cria `NotificacaoPreco` se o preço atual for menor que o preço pago;
- evita duplicidade pelo par `item_venda` e `preco_atual`;
- simula o envio imprimindo a mensagem no console;
- altera o status para `ENVIADA` e preenche `sent_at`.

Não existe endpoint HTTP para disparar essa verificação. O processo é interno, assíncrono e baseado em mensageria com Celery + Redis.

## Regras Implementadas

- `Cliente.cnpj` é obrigatório e único.
- `Produto.sku` é obrigatório e único.
- `CondicaoPagamento.dias` deve ser maior que zero.
- `PrecoCliente.preco` deve ser maior que zero.
- Só pode existir um preço ativo por cliente, produto e condição de pagamento.
- Alterações de preço geram `HistoricoPrecoCliente`.
- `ItemVenda.quantidade` e `ItemVenda.preco_unitario` devem ser maiores que zero.
- `ItemVenda.subtotal` é calculado automaticamente.
- `Venda.valor_total` é recalculado pelos itens.
- Notificações duplicadas para o mesmo item e preço atual são bloqueadas.

## Relatório por Cliente

Consulta por CNPJ:

```http
GET /api/relatorios/vendas-cliente/?cnpj=12345678000190
```

Consulta por razão social:

```http
GET /api/relatorios/vendas-cliente/?razao_social=Cliente Exemplo
```

Resposta resumida:

```json
{
  "cliente": {
    "id": 1,
    "cnpj": "12345678000190",
    "razao_social": "Cliente Exemplo LTDA",
    "email": "cliente@example.com"
  },
  "vendas": [
    {
      "id": 1,
      "data_venda": "2026-05-08",
      "valor_total": "3500.00",
      "condicao_pagamento": {
        "id": 1,
        "descricao": "30 dias",
        "dias": 30
      },
      "itens": [
        {
          "id": 1,
          "produto": {
            "id": 1,
            "sku": "NOTE-001",
            "descricao": "Notebook Profissional"
          },
          "quantidade": "1.00",
          "preco_unitario": "3500.00",
          "subtotal": "3500.00"
        }
      ]
    }
  ],
  "produtos_comprados": [
    {
      "produto_id": 1,
      "sku": "NOTE-001",
      "descricao": "Notebook Profissional",
      "quantidade_total": "1.00",
      "valor_total_gasto": "3500.00"
    }
  ],
  "valor_total_geral": "3500.00"
}
```

## Testes

Executar:

```bash
python -m pytest
```

Cobertura funcional criada:

- criar cliente;
- criar produto;
- criar condição de pagamento;
- criar preço por cliente;
- impedir preço ativo duplicado;
- criar venda com itens;
- calcular subtotal;
- atualizar total da venda;
- gerar notificação quando preço cai abaixo do preço comprado;
- não gerar notificação quando preço fica maior que o preço comprado;
- buscar relatório por CNPJ;
- buscar relatório por razão social;
- registrar histórico de alteração de preço.

## Como o Projeto Atende aos Requisitos

- Possui entidades novas além das três iniciais: `PrecoCliente`, `HistoricoPrecoCliente`, `Venda`, `ItemVenda` e `NotificacaoPreco`.
- Implementa tabela de preços específica por cliente, produto e condição de pagamento.
- Possui CRUD completo para clientes, produtos, condições, preços, vendas e itens.
- Possui endpoints somente leitura para notificações e histórico.
- Registra vendas e produtos comprados.
- Detecta automaticamente preço atual menor que preço pago anteriormente.
- Usa Celery + Redis para notificação assíncrona.
- Não possui endpoint para disparar notificação manual.
- Possui relatório por CNPJ ou razão social.
- Possui Swagger em `/api/docs/`.
- Possui README completo, testes automatizados e separação por models, serializers, views, services, tasks, urls e tests.

## Diferenciais

O projeto usa mensageria de verdade com Celery e Redis, preservando a responsividade da API e isolando o processamento de notificações. A organização segue Clean Code: views só orquestram HTTP, serializers validam entrada, services concentram regras de venda, preço e relatório, tasks cuidam do processamento assíncrono e signals garantem o disparo automático após commit da transação.
