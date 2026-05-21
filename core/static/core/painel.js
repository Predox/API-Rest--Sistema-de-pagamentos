const API_BASE = "/api";
const today = new Date().toISOString().slice(0, 10);

const state = {
  clientes: [],
  produtos: [],
  condicoes: [],
  precos: [],
  vendas: [],
  notificacoes: [],
  historicos: [],
};

const els = {};

function getCookie(name) {
  return document.cookie
    .split(";")
    .map((item) => item.trim())
    .find((item) => item.startsWith(`${name}=`))
    ?.split("=")[1];
}

function normalizeList(payload) {
  return Array.isArray(payload) ? payload : payload.results || [];
}

async function api(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken") || "",
      ...(options.headers || {}),
    },
    ...options,
  });

  const contentType = response.headers.get("content-type") || "";
  const body = contentType.includes("application/json") ? await response.json() : null;

  if (!response.ok) {
    throw new Error(body ? JSON.stringify(body) : response.statusText);
  }

  return body;
}

function money(value) {
  return Number(value || 0).toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
  });
}

function clienteName(id) {
  return state.clientes.find((item) => item.id === Number(id))?.razao_social || `Cliente #${id}`;
}

function produtoName(id) {
  const produto = state.produtos.find((item) => item.id === Number(id));
  return produto ? `${produto.sku} - ${produto.descricao}` : `Produto #${id}`;
}

function condicaoName(id) {
  const condicao = state.condicoes.find((item) => item.id === Number(id));
  return condicao ? `${condicao.descricao} (${condicao.dias} dias)` : `Condicao #${id}`;
}

function setStatus(message) {
  els.status.textContent = message;
}

async function run(message, action) {
  try {
    setStatus(message);
    await action();
    setStatus("Operacao concluida");
  } catch (error) {
    setStatus(error.message);
  }
}

async function loadAll() {
  const [clientes, produtos, condicoes, precos, vendas, notificacoes, historicos] =
    await Promise.all([
      api("/clientes/"),
      api("/produtos/"),
      api("/condicoes-pagamento/"),
      api("/precos-clientes/"),
      api("/vendas/"),
      api("/notificacoes/"),
      api("/historicos-precos/"),
    ]);

  state.clientes = normalizeList(clientes);
  state.produtos = normalizeList(produtos);
  state.condicoes = normalizeList(condicoes);
  state.precos = normalizeList(precos);
  state.vendas = normalizeList(vendas);
  state.notificacoes = normalizeList(notificacoes);
  state.historicos = normalizeList(historicos);

  render();
}

function optionHtml(items, getLabel) {
  return items.map((item) => `<option value="${item.id}">${getLabel(item)}</option>`).join("");
}

function keepSelection(select, html) {
  const current = select.value;
  select.innerHTML = html;
  if ([...select.options].some((option) => option.value === current)) {
    select.value = current;
  }
}

function render() {
  keepSelection(els.saleCliente, optionHtml(state.clientes, (item) => item.razao_social));
  keepSelection(
    els.saleProduto,
    optionHtml(state.produtos, (item) => `${item.sku} - ${item.descricao}`),
  );
  keepSelection(
    els.saleCondicao,
    optionHtml(state.condicoes, (item) => `${item.descricao} - ${item.dias} dias`),
  );

  els.metricClientes.textContent = state.clientes.length;
  els.metricProdutos.textContent = state.produtos.length;
  els.metricReceita.textContent = money(
    state.vendas.reduce((total, venda) => total + Number(venda.valor_total || 0), 0),
  );
  els.metricNotificacoes.textContent = state.notificacoes.length;

  els.selectedCliente.textContent = clienteName(els.saleCliente.value);
  els.selectedProduto.textContent = produtoName(els.saleProduto.value);

  els.priceList.innerHTML = state.precos
    .slice(0, 5)
    .map(
      (preco) =>
        `<div class="mini-row"><span>${produtoName(preco.produto)}</span><strong>${money(
          preco.preco,
        )}</strong></div>`,
    )
    .join("");

  els.salesTable.innerHTML =
    state.vendas
      .slice(0, 8)
      .map(
        (venda) => `<tr>
          <td>${clienteName(venda.cliente)}</td>
          <td>${condicaoName(venda.condicao_pagamento)}</td>
          <td>${venda.data_venda}</td>
          <td>${money(venda.valor_total)}</td>
        </tr>`,
      )
      .join("") || `<tr><td colspan="4" class="empty-state">Nenhum registro encontrado.</td></tr>`;

  els.notificationList.innerHTML =
    state.notificacoes
      .slice(0, 6)
      .map(
        (item) => `<article class="notification">
          <strong>${item.cliente_razao_social}</strong>
          <p>${item.mensagem}</p>
          <span>${money(item.preco_pago)} para ${money(item.preco_atual)}</span>
        </article>`,
      )
      .join("") || `<p class="empty-state">Sem alertas de preco.</p>`;

  els.historyTable.innerHTML =
    state.historicos
      .slice(0, 6)
      .map(
        (item) => `<tr>
          <td>${money(item.preco_anterior)}</td>
          <td>${money(item.preco_novo)}</td>
          <td>${new Date(item.alterado_em).toLocaleString("pt-BR")}</td>
        </tr>`,
      )
      .join("") || `<tr><td colspan="3" class="empty-state">Nenhum registro encontrado.</td></tr>`;
}

async function ensureDefaultCondicao() {
  const existing = state.condicoes.find((item) => item.dias === 30);
  if (existing) return existing;

  return api("/condicoes-pagamento/", {
    method: "POST",
    body: JSON.stringify({ descricao: "Faturado 30 dias", dias: 30, ativo: true }),
  });
}

async function savePrice({ cliente, produto, condicao_pagamento, preco }) {
  const current = state.precos.find(
    (item) =>
      item.ativo &&
      item.cliente === Number(cliente) &&
      item.produto === Number(produto) &&
      item.condicao_pagamento === Number(condicao_pagamento),
  );

  if (current) {
    return api(`/precos-clientes/${current.id}/`, {
      method: "PATCH",
      body: JSON.stringify({ preco }),
    });
  }

  return api("/precos-clientes/", {
    method: "POST",
    body: JSON.stringify({
      cliente: Number(cliente),
      produto: Number(produto),
      condicao_pagamento: Number(condicao_pagamento),
      preco,
      data_inicio: today,
      ativo: true,
    }),
  });
}

async function createScenario() {
  await run("Montando operacao ficticia", async () => {
    const suffix = String(Date.now()).slice(-8);
    const cnpj = `91${String(Date.now()).slice(-12)}`;
    const condicao = await ensureDefaultCondicao();

    const cliente = await api("/clientes/", {
      method: "POST",
      body: JSON.stringify({
        cnpj,
        razao_social: `Mercado Aurora ${suffix}`,
        email: `compras${suffix}@auroratrade.test`,
        ativo: true,
      }),
    });

    const produto = await api("/produtos/", {
      method: "POST",
      body: JSON.stringify({
        sku: `CAF-${suffix}`,
        descricao: "Cafe especial em graos 1kg",
        ativo: true,
      }),
    });

    await api("/precos-clientes/", {
      method: "POST",
      body: JSON.stringify({
        cliente: cliente.id,
        produto: produto.id,
        condicao_pagamento: condicao.id,
        preco: "3500.00",
        data_inicio: today,
        ativo: true,
      }),
    });

    await api("/vendas/", {
      method: "POST",
      body: JSON.stringify({
        cliente: cliente.id,
        condicao_pagamento: condicao.id,
        data_venda: today,
        itens: [{ produto: produto.id, quantidade: "1.00", preco_unitario: "3500.00" }],
      }),
    });

    await loadAll();
    els.saleCliente.value = cliente.id;
    els.saleProduto.value = produto.id;
    els.saleCondicao.value = condicao.id;
    els.salePreco.value = "3500.00";
    els.newPrice.value = "3000.00";
    render();
  });
}

function bindEvents() {
  els.refreshData.addEventListener("click", () => run("Atualizando dados", loadAll));
  els.seedScenario.addEventListener("click", createScenario);

  [els.saleCliente, els.saleProduto].forEach((select) => {
    select.addEventListener("change", render);
  });

  els.clientForm.addEventListener("submit", (event) => {
    event.preventDefault();
    run("Criando cliente", async () => {
      await api("/clientes/", {
        method: "POST",
        body: JSON.stringify({
          cnpj: els.clientCnpj.value,
          razao_social: els.clientName.value,
          email: els.clientEmail.value,
          ativo: true,
        }),
      });
      els.clientForm.reset();
      await loadAll();
    });
  });

  els.productForm.addEventListener("submit", (event) => {
    event.preventDefault();
    run("Criando produto", async () => {
      await api("/produtos/", {
        method: "POST",
        body: JSON.stringify({
          sku: els.productSku.value,
          descricao: els.productDescription.value,
          ativo: true,
        }),
      });
      els.productForm.reset();
      await loadAll();
    });
  });

  els.conditionForm.addEventListener("submit", (event) => {
    event.preventDefault();
    run("Criando condicao de pagamento", async () => {
      await api("/condicoes-pagamento/", {
        method: "POST",
        body: JSON.stringify({
          descricao: els.conditionDescription.value,
          dias: Number(els.conditionDays.value),
          ativo: true,
        }),
      });
      els.conditionForm.reset();
      await loadAll();
    });
  });

  els.saleForm.addEventListener("submit", (event) => {
    event.preventDefault();
    run("Registrando venda", async () => {
      await api("/vendas/", {
        method: "POST",
        body: JSON.stringify({
          cliente: Number(els.saleCliente.value),
          condicao_pagamento: Number(els.saleCondicao.value),
          data_venda: els.saleData.value,
          itens: [
            {
              produto: Number(els.saleProduto.value),
              quantidade: els.saleQuantidade.value,
              preco_unitario: els.salePreco.value,
            },
          ],
        }),
      });
      await loadAll();
    });
  });

  els.priceForm.addEventListener("submit", (event) => {
    event.preventDefault();
    run("Atualizando preco e aguardando notificacao", async () => {
      await savePrice({
        cliente: els.saleCliente.value,
        produto: els.saleProduto.value,
        condicao_pagamento: els.saleCondicao.value,
        preco: els.newPrice.value,
      });
      await new Promise((resolve) => setTimeout(resolve, 900));
      await loadAll();
    });
  });

  els.reportButton.addEventListener("click", () => {
    run("Carregando relatorio", async () => {
      const cliente = state.clientes.find((item) => item.id === Number(els.saleCliente.value));
      if (!cliente) return;
      const report = await api(`/relatorios/vendas-cliente/?cnpj=${cliente.cnpj}`);
      els.reportContent.innerHTML = `
        <strong>${report.cliente.razao_social}</strong>
        <div><span>Vendas</span><b>${report.vendas.length}</b></div>
        <div><span>Produtos comprados</span><b>${report.produtos_comprados.length}</b></div>
        <div><span>Total geral</span><b>${money(report.valor_total_geral)}</b></div>
      `;
    });
  });
}

function cacheElements() {
  [
    "status",
    "seedScenario",
    "refreshData",
    "metricClientes",
    "metricProdutos",
    "metricReceita",
    "metricNotificacoes",
    "saleForm",
    "saleCliente",
    "saleProduto",
    "saleCondicao",
    "saleData",
    "saleQuantidade",
    "salePreco",
    "priceForm",
    "newPrice",
    "selectedCliente",
    "selectedProduto",
    "priceList",
    "clientForm",
    "clientCnpj",
    "clientName",
    "clientEmail",
    "productForm",
    "productSku",
    "productDescription",
    "conditionForm",
    "conditionDescription",
    "conditionDays",
    "salesTable",
    "notificationList",
    "reportButton",
    "reportContent",
    "historyTable",
  ].forEach((id) => {
    els[id] = document.getElementById(id);
  });

  els.saleData.value = today;
}

document.addEventListener("DOMContentLoaded", () => {
  cacheElements();
  bindEvents();
  run("Carregando dados", loadAll);
});
