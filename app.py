from flask import Flask, abort, jsonify, render_template, request

from converters import CATEGORIAS, ConversaoErro, converter, listar_unidades

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html", categorias=CATEGORIAS)


@app.route("/conversor/<slug>")
def pagina_conversor(slug):
    categoria = CATEGORIAS.get(slug)
    if categoria is None:
        abort(404)
    return render_template(
        "conversor.html", slug=slug, cat=categoria, categorias=CATEGORIAS
    )


@app.route("/api/unidades/<slug>")
def api_unidades(slug):
    try:
        return jsonify(listar_unidades(slug))
    except ConversaoErro as erro:
        return jsonify({"erro": str(erro)}), 404


@app.route("/api/converter", methods=["POST"])
def api_converter():
    dados = request.get_json(silent=True) or {}
    try:
        resposta = converter(
            dados.get("categoria"), dados.get("de"), dados.get("para"), dados.get("valor")
        )
        return jsonify(resposta)
    except ConversaoErro as erro:
        return jsonify({"erro": str(erro)}), 400


@app.errorhandler(404)
def pagina_nao_encontrada(_erro):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(debug=True)
