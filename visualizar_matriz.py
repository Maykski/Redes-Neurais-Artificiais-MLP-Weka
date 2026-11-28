"""Lê os símbolos de matriz.arff e gera uma galeria HTML que funciona offline."""

# Para gerar o matriz_visual.html, execute: python visualizar_matriz.py --abrir

import argparse
import json
import re
import webbrowser
from html import escape
from pathlib import Path


LADO = 14


def ler_matrizes(arquivo):
    """Agrupa por classe e conserva a ordem dos 144 pixels de cada registro."""
    atributos = []
    grupos = {}
    em_dados = False
    registro = 0
    with arquivo.open(encoding="utf-8-sig") as entrada:
        for num_linha, texto in enumerate(entrada, 1):
            linha = texto.partition("%")[0].strip()
            if not linha:
                continue
            if not em_dados:
                if linha.lower().startswith("@attribute "):
                    _, nome, tipo = linha.split(maxsplit=2)
                    atributos.append((nome.lower(), tipo))
                elif linha.lower() == "@data":
                    esperados = [f"pixel{i}" for i in range(1, LADO * LADO + 1)] + ["class"]
                    if [nome for nome, _ in atributos] != esperados:
                        raise ValueError("Esperados pixel1 a pixel144 em ordem e class ao final.")
                    declaracao = re.fullmatch(r"\{([^{}]+)\}", atributos[-1][1])
                    if not declaracao:
                        raise ValueError("A declaração de class deve listar os símbolos entre chaves.")
                    grupos = {nome.strip(): [] for nome in declaracao[1].split(",")}
                    em_dados = True
                continue

            campos = [campo.strip() for campo in linha.split(",")]
            if len(campos) != LADO * LADO + 1:
                raise ValueError(f"Linha {num_linha}: esperados 144 pixels e uma classe.")
            classe = campos[-1]
            if classe not in grupos:
                raise ValueError(f"Linha {num_linha}: classe desconhecida {classe!r}.")
            try:
                valores = [float(campo) for campo in campos[:-1]]
            except ValueError:
                raise ValueError(f"Linha {num_linha}: há um pixel que não é numérico.") from None
            if any(valor not in (-1, 1) for valor in valores):
                raise ValueError(f"Linha {num_linha}: os pixels devem valer -1 ou 1.")

            # O primeiro grupo de 12 pixels vira a primeira linha do desenho, e assim por diante.
            pixels = [int(valor) for valor in valores]
            matriz = [pixels[inicio:inicio + LADO] for inicio in range(0, len(pixels), LADO)]
            registro += 1
            grupos[classe].append({"registro": registro, "matriz": matriz})
    if not registro:
        raise ValueError("O arquivo não contém registros na seção @data.")
    return grupos


PAGINA = """<!doctype html>
<html lang="pt-BR">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITULO__</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; background: #f5f6f3; color: #172920; font: 16px/1.5 system-ui, sans-serif; }
main { max-width: 1280px; margin: auto; padding: clamp(16px, 4vw, 48px); }
h1, h2, p { margin: 0; }
h1 { font-size: clamp(30px, 4vw, 46px); line-height: 1.15; letter-spacing: -.04em; }
.resumo { color: #526258; margin-top: 8px; }
.controles { display: flex; align-items: center; gap: 8px 20px; flex-wrap: wrap; margin: 24px 0 18px; }
.controles span, .controles label { display: inline-flex; align-items: center; gap: 7px; }
.legenda::before { content: ""; width: 12px; height: 12px; border: 1px solid #8b9e91; background: white; }
.legenda.ativo::before { background: #183e31; border-color: #183e31; }
.controles label { cursor: pointer; margin-left: auto; }
input { accent-color: #225740; }
#galeria { display: grid; grid-template-columns: repeat(auto-fit,minmax(min(100%,235px),1fr)); gap: 14px; }
article { background: white; border: 1px solid #d3dcd4; border-radius: 9px; padding: 16px; min-width: 0; }
h2 { font-size: 18px; font-weight: 650; }
table { width: min(100%, 216px); aspect-ratio: 1; margin: 14px auto; table-layout: fixed;
        border-spacing: 0; border: solid #d0d9d1; border-width: 1px 0 0 1px; }
td { padding: 0; text-align: center; border: solid #d0d9d1; border-width: 0 1px 1px 0;
     font: 10px/1 monospace; color: transparent; }
td.ativo { background: #183e31; border-color: #355346; }
body.valores td { color: #516358; }
body.valores td.ativo { color: white; }
select { width: 100%; padding: 6px 8px; font: inherit; color: inherit; background: #f5f8f5;
         border: 1px solid #bac9bd; border-radius: 5px; }
@media (max-width: 550px) { .controles label { margin-left: 0; } }
</style>
<main>
  <h1>__TITULO__</h1>
  <p class="resumo">__RESUMO__</p>
  <div class="controles">
    <span class="legenda ativo">1 · Símbolo</span><span class="legenda">−1 · Fundo</span>
    <label><input type="checkbox" id="valores"> Mostrar valores nos pixels</label>
  </div>
  <div id="galeria"></div>
</main>
<script type="application/json" id="dados">__DADOS__</script>
<script>
const grupos = JSON.parse(document.querySelector('#dados').textContent);
const galeria = document.querySelector('#galeria');
document.querySelector('#valores').onchange = event => {
  document.body.classList.toggle('valores', event.target.checked);
};

function desenhar(tabela, exemplo, classe) {
  tabela.replaceChildren();
  tabela.setAttribute('aria-label', classe + ', registro ' + exemplo.registro);
  for (const linha of exemplo.matriz) {
    const tr = tabela.insertRow();
    for (const valor of linha) {
      const td = tr.insertCell();
      td.textContent = valor;
      if (valor === 1) td.className = 'ativo';
    }
  }
}

for (const [classe, exemplos] of Object.entries(grupos)) {
  if (exemplos.length === 0) continue;
  const cartao = document.createElement('article');
  const titulo = document.createElement('h2');
  titulo.textContent = classe;
  const tabela = document.createElement('table');
  const seletor = document.createElement('select');
  seletor.setAttribute('aria-label', 'Registro da classe ' + classe);
  exemplos.forEach((exemplo, i) => {
    seletor.add(new Option('Registro ' + exemplo.registro + ' · ' + (i+1) + ' de ' + exemplos.length, i));
  });
  seletor.onchange = () => desenhar(tabela, exemplos[seletor.selectedIndex], classe);
  desenhar(tabela, exemplos[0], classe);
  cartao.append(titulo, tabela, seletor);
  galeria.append(cartao);
}
</script>
</html>
"""


def gerar_galeria(arquivo):
    grupos = ler_matrizes(arquivo)
    total = sum(len(exemplos) for exemplos in grupos.values())
    classes_presentes = sum(bool(exemplos) for exemplos in grupos.values())
    resumo = f"{escape(arquivo.name)} · {total} registros · {classes_presentes} classes"
    dados = json.dumps(grupos, separators=(",", ":")).replace("<", r"\u003c")
    titulo = f"Matrizes {LADO} × {LADO}"
    pagina = (PAGINA.replace("__TITULO__", titulo)
              .replace("__DADOS__", dados).replace("__RESUMO__", resumo, 1))
    destino = arquivo.with_name(arquivo.stem + "_visual.html")
    destino.write_text(pagina, encoding="utf-8")
    return destino


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", nargs="?", type=Path, default=Path(__file__).with_name("matriz.arff"))
    parser.add_argument("--abrir", action="store_true", help="abre a galeria no navegador")
    args = parser.parse_args()
    try:
        galeria = gerar_galeria(args.arquivo)
    except (OSError, ValueError) as erro:
        parser.exit(1, f"Erro: {erro}\n")
    print(f"Galeria salva em {galeria.resolve()}")
    if args.abrir:
        webbrowser.open(galeria.resolve().as_uri())