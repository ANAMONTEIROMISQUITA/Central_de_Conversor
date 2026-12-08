(function () {
  "use strict";

  const raiz = document.getElementById("conversor");
  const slug = raiz.dataset.slug;
  const ehMoeda = raiz.dataset.moeda === "sim";

  const formulario = document.getElementById("formulario");
  const selDe = document.getElementById("de");
  const selPara = document.getElementById("para");
  const campoValor = document.getElementById("valor");
  const botao = document.getElementById("converter");
  const botaoTrocar = document.getElementById("trocar");
  const aviso = document.getElementById("aviso");
  const saida = document.getElementById("saida");
  const saidaDe = document.getElementById("saida-de");
  const saidaValor = document.getElementById("saida-valor");
  const saidaTaxa = document.getElementById("saida-taxa");
  const info = document.getElementById("info");

  let simbolos = {};  
  let nomes = {};      
  let jaConverteu = false;

  function lerNumero(texto) {
    let s = texto.trim().replace(/\s/g, "");
    if (!s) return NaN;
    if (s.includes(",") && s.includes(".")) {
      if (s.lastIndexOf(",") > s.lastIndexOf(".")) {
        s = s.replace(/\./g, "").replace(",", ".");
      } else {
        s = s.replace(/,/g, "");
      }
    } else if (s.includes(",")) {
      s = s.replace(",", ".");
    }
    return Number(s);
  }

  function formatar(n, comoMoeda) {
    if (n === 0) return "0";
    const abs = Math.abs(n);
    if (abs >= 1e15 || abs < 1e-7) {
      return n.toExponential(6).replace(".", ",");
    }
    const opcoes = comoMoeda
      ? { minimumFractionDigits: 2, maximumFractionDigits: abs >= 1 ? 2 : 6 }
      : { maximumFractionDigits: abs >= 1 ? 6 : 10 };
    return new Intl.NumberFormat("pt-BR", opcoes).format(n);
  }

  function mostrarErro(mensagem) {
    aviso.textContent = mensagem;
    aviso.hidden = false;
    saida.hidden = true;
  }

  function limparErro() {
    aviso.hidden = true;
    aviso.textContent = "";
  }

  function preencher(select, unidades) {
    select.innerHTML = "";
    unidades.forEach(function (u) {
      const opcao = document.createElement("option");
      opcao.value = u.codigo;
      opcao.textContent = u.nome;
      select.appendChild(opcao);
    });
  }

  async function carregarUnidades() {
    try {
      const resp = await fetch("/api/unidades/" + encodeURIComponent(slug));
      const dados = await resp.json();
      if (!resp.ok) throw new Error(dados.erro || "Falha ao carregar.");

      dados.unidades.forEach(function (u) {
        simbolos[u.codigo] = u.simbolo;
        nomes[u.codigo] = u.nome;
      });
      preencher(selDe, dados.unidades);
      preencher(selPara, dados.unidades);
      selDe.value = dados.padrao[0];
      selPara.value = dados.padrao[1];
      selDe.disabled = false;
      selPara.disabled = false;
      botao.disabled = false;
      if (dados.info) info.textContent = dados.info;
      campoValor.focus();
    } catch (erro) {
      mostrarErro("Não foi possível carregar as unidades.");
    }
  }

  async function converter() {
    limparErro();
    const numero = lerNumero(campoValor.value);
    if (Number.isNaN(numero)) {
      mostrarErro("Digite um número válido para converter.");
      return;
    }

    botao.disabled = true;
    botao.textContent = "Convertendo...";
    try {
      const resp = await fetch("/api/converter", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          categoria: slug,
          de: selDe.value,
          para: selPara.value,
          valor: numero,
        }),
      });
      const dados = await resp.json();
      if (!resp.ok) {
        mostrarErro(dados.erro || "Não foi possível converter.");
        return;
      }

      const de = simbolos[selDe.value];
      const para = simbolos[selPara.value];
      saidaDe.textContent = formatar(numero, ehMoeda) + " " + de + " equivale a";
      saidaValor.innerHTML = "";
      saidaValor.append(formatar(dados.resultado, ehMoeda));
      const unidade = document.createElement("span");
      unidade.className = "saida__unidade";
      unidade.textContent = para;
      saidaValor.appendChild(unidade);

      if (typeof dados.taxa === "number") {
        saidaTaxa.textContent = "1 " + de + " = " + formatar(dados.taxa, false) + " " + para;
      } else {
        saidaTaxa.textContent = "";
      }
      if (dados.info) info.textContent = dados.info;

      saida.hidden = false;
      jaConverteu = true;
    } catch (erro) {
      mostrarErro("Sem resposta do servidor. Confira se o app.py está rodando.");
    } finally {
      botao.disabled = false;
      botao.textContent = "Converter";
    }
  }

  formulario.addEventListener("submit", function (evento) {
    evento.preventDefault();
    converter();
  });

  botaoTrocar.addEventListener("click", function () {
    const guardado = selDe.value;
    selDe.value = selPara.value;
    selPara.value = guardado;
    if (jaConverteu) converter();
  });

  [selDe, selPara].forEach(function (sel) {
    sel.addEventListener("change", function () {
      if (jaConverteu) converter();
    });
  });

  carregarUnidades();
})();
