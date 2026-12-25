const $ = (seletor) => document.querySelector(seletor);
const uf = $("#uf");
const municipio = $("#municipio");
const ano = $("#ano");
const etapa = $("#etapa");
const status = $("#status");
const aplicar = $("#aplicar");
const numero = new Intl.NumberFormat("pt-BR", {maximumFractionDigits: 1});
const percentual = (valor) => valor == null ? "Indisponível" : `${numero.format(valor)}%`;
const diferenca = (valor) => valor == null ? "Indisponível" :
  `${valor > 0 ? "+" : ""}${numero.format(valor)} p.p.`;
let visao = "trajetoria";
let municipioTrajetoria = "2512705";
let cenario = {natureza: null, anos: []};
let pedidoTerritorio = 0;
let pedidoAnalise = 0;

async function obter(url) {
  const resposta = await fetch(url, {cache: "no-store"});
  if (!resposta.ok) throw new Error(`Consulta indisponível (HTTP ${resposta.status}).`);
  return resposta.json();
}

function opcao(valor, texto) {
  return new Option(texto, valor);
}

async function carregarMunicipios(preferido = "") {
  const pedido = ++pedidoTerritorio;
  ++pedidoAnalise;
  aplicar.disabled = true;
  municipio.disabled = true;
  municipio.replaceChildren(opcao("", "Carregando…"));
  try {
    const dados = await obter(`/api/territorios?uf=${encodeURIComponent(uf.value)}`);
    if (pedido !== pedidoTerritorio) return;
    municipio.replaceChildren();
    if (visao === "presenca") municipio.add(opcao("", "Todos os municípios"));
    for (const item of dados.municipios) {
      municipio.add(opcao(item.id_municipio, item.nome_municipio));
    }
    if ([...municipio.options].some((item) => item.value === preferido)) municipio.value = preferido;
    municipio.disabled = false;
    aplicar.disabled = false;
    await consultar();
  } catch (erro) {
    if (pedido === pedidoTerritorio) status.textContent = erro.message;
  }
}

function celula(texto) {
  const td = document.createElement("td");
  td.textContent = texto;
  return td;
}

function renderizarMetricas(linha) {
  const metricas = $("#metricas");
  metricas.replaceChildren();
  const itens = [
    ["TDI municipal", percentual(linha?.taxa_distorcao), "Taxa observada", "M"],
    ["Mediana da UF", percentual(linha?.mediana_uf), "Referência municipal da edição", "UF"],
    ["Diferença", diferenca(linha?.diferenca_pp), "Município menos mediana", "Δ"]
  ];
  for (const [rotulo, valor, detalhe, icone] of itens) {
    const card = document.createElement("div");
    card.className = "rounded-2xl border border-gray-200 bg-white p-5";
    const simbolo = document.createElement("span");
    simbolo.className = "metric-icon";
    simbolo.textContent = icone;
    simbolo.setAttribute("aria-hidden", "true");
    const nome = document.createElement("span");
    nome.className = "metric-label";
    nome.textContent = rotulo;
    const valorEl = document.createElement("strong");
    valorEl.className = "metric-value";
    valorEl.textContent = valor;
    const nota = document.createElement("span");
    nota.className = "metric-detail";
    nota.textContent = detalhe;
    card.append(simbolo, nome, valorEl, nota);
    metricas.append(card);
  }
}

function elementoSvg(nome, atributos, texto = "") {
  const el = document.createElementNS("http://www.w3.org/2000/svg", nome);
  for (const [chave, valor] of Object.entries(atributos)) el.setAttribute(chave, valor);
  if (texto) el.textContent = texto;
  return el;
}

function renderizarGrafico(serie) {
  const area = $("#grafico");
  area.replaceChildren();
  if (!serie.length) {
    area.textContent = "Sem observações de TDI para o município no período.";
    return;
  }
  const svg = elementoSvg("svg", {viewBox: "0 0 640 270", role: "img",
    "aria-label": "Evolução da TDI municipal, mediana da UF e anos com projetos. Valores detalhados na tabela abaixo."});
  const valores = serie.flatMap((l) => [l.taxa_distorcao, l.mediana_uf]).filter((v) => v != null);
  const teto = Math.max(10, Math.ceil(Math.max(0, ...valores) / 10) * 10);
  const x = (i) => serie.length === 1 ? 340 : 52 + i * 560 / (serie.length - 1);
  const y = (v) => 232 - 212 * v / teto;
  for (let i = 0; i <= 5; i++) {
    const v = teto * i / 5;
    svg.append(elementoSvg("line", {x1: 52, x2: 612, y1: y(v), y2: y(v), stroke: "#e1e6ee"}));
    svg.append(elementoSvg("text", {x: 44, y: y(v) + 4, "text-anchor": "end", fill: "#475467", "font-size": 12}, `${numero.format(v)}%`));
  }
  serie.forEach((l, i) => {
    if (l.tem_projeto) {
      svg.append(elementoSvg("line", {x1: x(i), x2: x(i), y1: 20, y2: 232,
        stroke: "#9a5116", "stroke-width": 2, "stroke-dasharray": "5 4"}));
    }
    svg.append(elementoSvg("text", {x: x(i), y: 255, "text-anchor": "middle",
      fill: "#475467", "font-size": 12}, String(l.ano)));
  });
  for (const [campo, cor] of [["mediana_uf", "#087f8c"], ["taxa_distorcao", "#3641d6"]]) {
    let anterior = null;
    serie.forEach((l, i) => {
      if (l[campo] == null) { anterior = null; return; }
      const ponto = [x(i), y(l[campo])];
      if (anterior) svg.append(elementoSvg("line", {x1: anterior[0], y1: anterior[1],
        x2: ponto[0], y2: ponto[1], stroke: cor, "stroke-width": 3, "stroke-linecap": "round"}));
      svg.append(elementoSvg("circle", {cx: ponto[0], cy: ponto[1], r: 4, fill: cor, stroke: "white", "stroke-width": 1}));
      anterior = ponto;
    });
  }
  area.append(svg);
}

function renderizarTrajetoria(serie) {
  const atual = serie.find((l) => l.ano === Number(ano.value));
  renderizarMetricas(atual);
  renderizarGrafico(serie);
  const corpo = $("#serie");
  corpo.replaceChildren();
  for (const linha of serie) {
    const tr = document.createElement("tr");
    for (const texto of [linha.ano, percentual(linha.taxa_distorcao), percentual(linha.mediana_uf),
      diferenca(linha.diferenca_pp), `${linha.municipios_com_tdi} de ${linha.municipios_edicao}`, linha.tem_projeto ? "Sim" : "—"]) {
      tr.append(celula(texto));
    }
    corpo.append(tr);
  }
}

function atualizarOrigem() {
  const real = cenario.natureza === "real";
  $("#modo-base").textContent = real ? "Demonstração real local" : "Projetos sintéticos";
  $("#aviso-origem").textContent = real
    ? "Demonstração real local. Os projetos, instituições e beneficiados vêm dos totais informados na planilha do Instituto. A TDI é do INEP."
    : "Projetos sintéticos. Os quantitativos são fictícios e as anomalias implantadas favorecem a associação com quedas da TDI. As taxas são oficiais do INEP.";
  $("#legenda-projetos").textContent = real ? "Ano com projetos informados" : "Ano com projetos fictícios";
  $("#metodo-projetos").textContent = real
    ? "A fonte institucional cobre 2020 a 2025. As contagens são os totais informados por município e ano. A fonte não confirma a deduplicação de pessoas ou instituições entre ações."
    : "A simulação cobre 2019 a 2025 e seleciona quedas atípicas em relação à UF. Em 2025, os projetos fictícios coincidem com a queda observada entre 2024 e 2025. A associação foi planejada para demonstrar o painel.";
}

function renderizarPresenca(linhas) {
  const corpo = $("#registros");
  corpo.replaceChildren();
  const contagem = linhas.filter((l) => l.tem_registro_projetos).length;
  $("#resumo-presenca").textContent = !cenario.anos.includes(Number(ano.value))
    ? "Ano fora da cobertura da fonte de projetos."
    : contagem + " de " + linhas.length + " municípios com registro neste recorte.";
  const nomes = {
    simulada: "Simulado", registrada: "Informado", sem_registro: "Sem registro",
    fora_periodo: "Fora da cobertura"
  };
  const ordenadas = [...linhas].sort((a, b) =>
    Number(b.tem_registro_projetos) - Number(a.tem_registro_projetos) ||
    (b.nr_projetos ?? 0) - (a.nr_projetos ?? 0));
  for (const linha of ordenadas) {
    const tr = document.createElement("tr");
    tr.append(celula(linha.nome_municipio));
    const estado = celula("");
    const selo = document.createElement("span");
    selo.className = "pill " + linha.estado_presenca;
    selo.textContent = nomes[linha.estado_presenca];
    estado.append(selo);
    tr.append(estado);
    for (const valor of [linha.nr_projetos, linha.nr_instituicoes, linha.nr_beneficiados]) {
      tr.append(celula(valor == null ? "—" : numero.format(valor)));
    }
    tr.append(celula(percentual(linha.taxa_distorcao)));
    corpo.append(tr);
  }
}

async function consultar() {
  const pedido = ++pedidoAnalise;
  if (visao === "trajetoria" && !municipio.value) {
    status.textContent = "Selecione um município para consultar a trajetória.";
    return;
  }
  const parametros = new URLSearchParams({uf: uf.value, ano: ano.value, etapa: etapa.value});
  if (municipio.value) parametros.set("municipio", municipio.value);
  aplicar.disabled = true;
  status.textContent = "Consultando a base…";
  try {
    const dados = await obter(`/api/analise?${parametros}`);
    if (pedido !== pedidoAnalise) return;
    $("#versao").textContent = dados.versao;
    cenario = dados.cenario_projetos;
    atualizarOrigem();
    if (visao === "trajetoria") renderizarTrajetoria(dados.trajetoria);
    else renderizarPresenca(dados.presenca);
    status.textContent = "Consulta atualizada.";
  } catch (erro) {
    if (pedido === pedidoAnalise) status.textContent = erro.message;
  } finally {
    if (pedido === pedidoAnalise) aplicar.disabled = false;
  }
}

$("#filtros").addEventListener("submit", (evento) => { evento.preventDefault(); consultar(); });
uf.addEventListener("change", () => carregarMunicipios());
document.querySelectorAll("[data-visao]").forEach((botao) => {
  botao.addEventListener("click", () => {
    if (visao === botao.dataset.visao) return;
    if (visao === "trajetoria") municipioTrajetoria = municipio.value;
    visao = botao.dataset.visao;
    document.querySelectorAll("[data-visao]").forEach((b) => {
      if (b === botao) b.setAttribute("aria-current", "page");
      else b.removeAttribute("aria-current");
    });
    $("#trajetoria").hidden = visao !== "trajetoria";
    $("#presenca").hidden = visao !== "presenca";
    $("#titulo").textContent = visao === "trajetoria" ? "Trajetória da distorção idade-série" : "Projetos e alcance";
    $("#descricao").textContent = visao === "trajetoria" ?
      "Compare a taxa municipal com a mediana dos municípios da mesma UF, na mesma edição e etapa." :
      "Veja os quantitativos por município e ano ao lado da TDI oficial.";
    carregarMunicipios(visao === "trajetoria" ? municipioTrajetoria : "");
  });
});

async function iniciar() {
  for (let valor = 2025; valor >= 2019; valor--) ano.add(opcao(valor, valor));
  aplicar.disabled = true;
  status.textContent = "Carregando filtros…";
  try {
    const dados = await obter("/api/territorios");
    for (const item of dados.ufs) uf.add(opcao(item.sigla_uf, `${item.sigla_uf} · ${item.nome_uf}`));
    uf.value = "PB";
    await carregarMunicipios(municipioTrajetoria);
  } catch (erro) {
    status.textContent = erro.message;
  }
}

iniciar();
