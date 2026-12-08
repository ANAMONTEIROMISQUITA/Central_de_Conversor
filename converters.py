"""Lógica de conversão
"""
import json
import time
import urllib.request
from math import isfinite


class ConversaoErro(Exception):
    """Erro de validação mostrado ao usuário."""


CATEGORIAS = {
    "moedas": {
        "nome": "Moedas",
        "icone": "¥ $ €",
        "desc": "Todas as moedas do mundo, com cotação atualizada.",
        "padrao": ("JPY", "BRL"),
        "cor": "marinho",
    },
    "temperatura": {
        "nome": "Temperatura",
        "icone": "°C",
        "desc": "Celsius, Fahrenheit e Kelvin.",
        "padrao": ("C", "F"),
        "cor": "vinho",
    },
    "comprimento": {
        "nome": "Comprimento",
        "icone": "↔",
        "desc": "De milímetros a milhas náuticas.",
        "padrao": ("km", "mi"),
        "cor": "cinza",
    },
    "area": {
        "nome": "Área",
        "icone": "□",
        "desc": "Metros quadrados, hectares, acres e alqueires.",
        "padrao": ("m2", "ha"),
        "cor": "creme",
    },
    "massa": {
        "nome": "Massa",
        "icone": "kg",
        "desc": "Gramas, quilos, libras, arrobas e mais.",
        "padrao": ("kg", "lb"),
        "cor": "marinho",
    },
    "volume": {
        "nome": "Volume",
        "icone": "L",
        "desc": "Litros, galões, xícaras e colheres.",
        "padrao": ("l", "gal_us"),
        "cor": "vinho",
    },
    "velocidade": {
        "nome": "Velocidade",
        "icone": "km/h",
        "desc": "Quilômetros por hora, milhas, nós e Mach.",
        "padrao": ("kmh", "mph"),
        "cor": "cinza",
    },
    "tempo": {
        "nome": "Tempo",
        "icone": "h",
        "desc": "De milissegundos a anos.",
        "padrao": ("h", "min"),
        "cor": "creme",
    },
    "dados": {
        "nome": "Dados",
        "icone": "GB",
        "desc": "Bits, bytes, megabytes, gibibytes e companhia.",
        "padrao": ("gb", "mb"),
        "cor": "marinho",
    },
}


UNIDADES = {
    
    "comprimento": {
        "mm": ("Milímetro", "mm", 0.001),
        "cm": ("Centímetro", "cm", 0.01),
        "m": ("Metro", "m", 1),
        "km": ("Quilômetro", "km", 1000),
        "in": ("Polegada", "pol", 0.0254),
        "ft": ("Pé", "pé", 0.3048),
        "yd": ("Jarda", "jd", 0.9144),
        "mi": ("Milha", "mi", 1609.344),
        "nmi": ("Milha náutica", "mn", 1852),
    },
    
    "area": {
        "mm2": ("Milímetro quadrado", "mm²", 1e-6),
        "cm2": ("Centímetro quadrado", "cm²", 1e-4),
        "m2": ("Metro quadrado", "m²", 1),
        "km2": ("Quilômetro quadrado", "km²", 1e6),
        "ha": ("Hectare", "ha", 10_000),
        "in2": ("Polegada quadrada", "pol²", 0.00064516),
        "ft2": ("Pé quadrado", "pé²", 0.09290304),
        "yd2": ("Jarda quadrada", "jd²", 0.83612736),
        "ac": ("Acre", "ac", 4046.8564224),
        "alq_sp": ("Alqueire paulista", "alq. paulista", 24_200),
        "alq_mg": ("Alqueire mineiro", "alq. mineiro", 48_400),
    },
    
    "massa": {
        "mg": ("Miligrama", "mg", 1e-6),
        "g": ("Grama", "g", 0.001),
        "kg": ("Quilograma", "kg", 1),
        "t": ("Tonelada", "t", 1000),
        "oz": ("Onça", "oz", 0.028349523125),
        "lb": ("Libra", "lb", 0.45359237),
        "arroba": ("Arroba", "@", 15),
        "ct": ("Quilate", "ct", 0.0002),
    },
    
    "volume": {
        "ml": ("Mililitro", "mL", 0.001),
        "l": ("Litro", "L", 1),
        "m3": ("Metro cúbico", "m³", 1000),
        "tsp_us": ("Colher de chá (EUA)", "colher chá", 0.00492892159375),
        "tbsp_us": ("Colher de sopa (EUA)", "colher sopa", 0.01478676478125),
        "floz_us": ("Onça fluida (EUA)", "fl oz", 0.0295735295625),
        "cup_us": ("Xícara (EUA)", "xícara", 0.2365882365),
        "pt_us": ("Pint (EUA)", "pt", 0.473176473),
        "gal_us": ("Galão (EUA)", "gal", 3.785411784),
        "gal_uk": ("Galão (Reino Unido)", "gal UK", 4.54609),
    },
    
    "velocidade": {
        "ms": ("Metro por segundo", "m/s", 1),
        "kmh": ("Quilômetro por hora", "km/h", 1 / 3.6),
        "mph": ("Milha por hora", "mph", 0.44704),
        "kn": ("Nó", "nós", 1852 / 3600),
        "fts": ("Pé por segundo", "pé/s", 0.3048),
        "mach": ("Mach (nível do mar)", "Mach", 340.29),
    },
    
    "tempo": {
        "ms": ("Milissegundo", "ms", 0.001),
        "s": ("Segundo", "s", 1),
        "min": ("Minuto", "min", 60),
        "h": ("Hora", "h", 3600),
        "d": ("Dia", "dias", 86_400),
        "sem": ("Semana", "sem", 604_800),
        "mes": ("Mês (médio)", "meses", 2_629_746),
        "ano": ("Ano", "anos", 31_556_952),
    },
    
    "dados": {
        "bit": ("Bit", "bit", 0.125),
        "b": ("Byte", "B", 1),
        "kb": ("Quilobyte (1.000 B)", "KB", 1000),
        "mb": ("Megabyte (1.000 KB)", "MB", 1000**2),
        "gb": ("Gigabyte (1.000 MB)", "GB", 1000**3),
        "tb": ("Terabyte (1.000 GB)", "TB", 1000**4),
        "kib": ("Kibibyte (1.024 B)", "KiB", 1024),
        "mib": ("Mebibyte (1.024 KiB)", "MiB", 1024**2),
        "gib": ("Gibibyte (1.024 MiB)", "GiB", 1024**3),
        "tib": ("Tebibyte (1.024 GiB)", "TiB", 1024**4),
    },
}

TEMPERATURAS = {
    "C": ("Celsius", "°C"),
    "F": ("Fahrenheit", "°F"),
    "K": ("Kelvin", "K"),
}

ZERO_ABSOLUTO_C = -273.15


URL_COTACOES = "https://open.er-api.com/v6/latest/USD"
TTL_COTACOES = 60 * 60  

NOMES_MOEDAS = {
    "BRL": "Real brasileiro", "USD": "Dólar americano", "EUR": "Euro",
    "JPY": "Iene japonês", "GBP": "Libra esterlina", "CNY": "Yuan chinês",
    "KRW": "Won sul-coreano", "ARS": "Peso argentino", "CLP": "Peso chileno",
    "COP": "Peso colombiano", "MXN": "Peso mexicano", "UYU": "Peso uruguaio",
    "PYG": "Guarani paraguaio", "BOB": "Boliviano", "PEN": "Sol peruano",
    "VES": "Bolívar venezuelano", "CRC": "Colón costarriquenho",
    "DOP": "Peso dominicano", "GTQ": "Quetzal guatemalteco",
    "CUP": "Peso cubano", "JMD": "Dólar jamaicano", "CAD": "Dólar canadense",
    "AUD": "Dólar australiano", "NZD": "Dólar neozelandês",
    "CHF": "Franco suíço", "SEK": "Coroa sueca", "NOK": "Coroa norueguesa",
    "DKK": "Coroa dinamarquesa", "ISK": "Coroa islandesa",
    "PLN": "Zloty polonês", "CZK": "Coroa tcheca", "HUF": "Florim húngaro",
    "RON": "Leu romeno", "BGN": "Lev búlgaro", "TRY": "Lira turca",
    "RUB": "Rublo russo", "UAH": "Hryvnia ucraniana", "INR": "Rupia indiana",
    "IDR": "Rupia indonésia", "PKR": "Rupia paquistanesa",
    "LKR": "Rupia do Sri Lanka", "NPR": "Rupia nepalesa",
    "BDT": "Taka bengalesa", "THB": "Baht tailandês", "VND": "Dong vietnamita",
    "PHP": "Peso filipino", "MYR": "Ringgit malaio",
    "SGD": "Dólar de Singapura", "HKD": "Dólar de Hong Kong",
    "TWD": "Novo dólar taiwanês", "ILS": "Novo shekel israelense",
    "AED": "Dirham dos Emirados", "SAR": "Rial saudita", "QAR": "Rial catariano",
    "KWD": "Dinar kuwaitiano", "EGP": "Libra egípcia", "ZAR": "Rand sul-africano",
    "NGN": "Naira nigeriana", "KES": "Xelim queniano", "MAD": "Dirham marroquino",
    "KZT": "Tenge cazaque", "IRR": "Rial iraniano", "IQD": "Dinar iraquiano",
}
PRIORIDADE_MOEDAS = ["BRL", "USD", "EUR", "JPY", "GBP"]

# quado a internet falhar
COTACOES_OFFLINE = {
    "USD": 1, "BRL": 5.4, "EUR": 0.92, "JPY": 150, "GBP": 0.78, "CNY": 7.2,
    "KRW": 1380, "ARS": 1000, "CLP": 950, "COP": 4200, "MXN": 18.5,
    "UYU": 41, "PYG": 7800, "BOB": 6.9, "PEN": 3.75, "CAD": 1.38,
    "AUD": 1.52, "NZD": 1.66, "CHF": 0.88, "SEK": 10.6, "NOK": 10.8,
    "DKK": 6.9, "PLN": 4.0, "CZK": 23.5, "HUF": 370, "TRY": 34,
    "INR": 84, "IDR": 15800, "THB": 34, "VND": 25000, "PHP": 58,
    "MYR": 4.4, "SGD": 1.34, "HKD": 7.8, "TWD": 32, "ILS": 3.7,
    "AED": 3.67, "SAR": 3.75, "EGP": 49, "ZAR": 18, "NGN": 1600,
}

_cache = {"ts": 0.0, "rates": None, "atualizado": None, "fonte": None}


def obter_cotacoes():
    """Devolve (taxas_em_relacao_ao_USD, fonte, data_de_atualização)."""
    agora = time.time()
    if _cache["rates"] and agora - _cache["ts"] < TTL_COTACOES:
        return _cache["rates"], _cache["fonte"], _cache["atualizado"]

    try:
        with urllib.request.urlopen(URL_COTACOES, timeout=6) as resp:
            dados = json.load(resp)
        if dados.get("result") == "success" and dados.get("rates"):
            _cache.update(
                ts=agora,
                rates=dados["rates"],
                atualizado=dados.get("time_last_update_utc"),
                fonte="online",
            )
            return _cache["rates"], "online", _cache["atualizado"]
    except Exception:
        pass  

    if _cache["rates"]: 
        return _cache["rates"], _cache["fonte"], _cache["atualizado"]
    return COTACOES_OFFLINE, "offline", None


def _lista_moedas(rates):
    def chave(codigo):
        if codigo in PRIORIDADE_MOEDAS:
            return (0, PRIORIDADE_MOEDAS.index(codigo), "")
        return (1, 0, NOMES_MOEDAS.get(codigo, codigo).lower())

    itens = []
    for codigo in sorted(rates, key=chave):
        nome = NOMES_MOEDAS.get(codigo)
        itens.append({
            "codigo": codigo,
            "nome": f"{codigo} - {nome}" if nome else codigo,
            "simbolo": codigo,
        })
    return itens


def _info_moedas(fonte, atualizado):
    if fonte == "online":
        return f"Cotações atualizadas em {atualizado}." if atualizado else "Cotações atualizadas."
    return "Sem internet no servidor: usando cotações aproximadas. Ligue a internet para valores atuais."


def listar_unidades(slug):
    if slug not in CATEGORIAS:
        raise ConversaoErro("Categoria não encontrada.")

    info = None
    if slug == "moedas":
        rates, fonte, atualizado = obter_cotacoes()
        unidades = _lista_moedas(rates)
        info = _info_moedas(fonte, atualizado)
    elif slug == "temperatura":
        unidades = [
            {"codigo": c, "nome": f"{nome} ({simb})", "simbolo": simb}
            for c, (nome, simb) in TEMPERATURAS.items()
        ]
    else:
        unidades = [
            {"codigo": c, "nome": f"{nome} ({simb})", "simbolo": simb}
            for c, (nome, simb, _fator) in UNIDADES[slug].items()
        ]

    return {"unidades": unidades, "padrao": list(CATEGORIAS[slug]["padrao"]), "info": info}


def _para_celsius(v, unidade):
    if unidade == "C":
        return v
    if unidade == "F":
        return (v - 32) * 5 / 9
    return v - 273.15  # K


def _de_celsius(c, unidade):
    if unidade == "C":
        return c
    if unidade == "F":
        return c * 9 / 5 + 32
    return c + 273.15  # K


def _ler_valor(valor):
    if isinstance(valor, str):
        valor = valor.strip().replace(",", ".")
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ConversaoErro("Digite um número válido.")
    if not isfinite(numero):
        raise ConversaoErro("Digite um número válido.")
    return numero


def converter(categoria, de, para, valor):
    if categoria not in CATEGORIAS:
        raise ConversaoErro("Categoria não encontrada.")
    numero = _ler_valor(valor)

    if categoria == "moedas":
        rates, fonte, atualizado = obter_cotacoes()
        if de not in rates or para not in rates:
            raise ConversaoErro("Moeda não encontrada.")
        taxa = rates[para] / rates[de]
        return {
            "resultado": numero * taxa,
            "taxa": taxa,
            "info": _info_moedas(fonte, atualizado),
        }

    if categoria == "temperatura":
        if de not in TEMPERATURAS or para not in TEMPERATURAS:
            raise ConversaoErro("Unidade não encontrada.")
        celsius = _para_celsius(numero, de)
        if celsius < ZERO_ABSOLUTO_C - 1e-9:
            raise ConversaoErro("Essa temperatura está abaixo do zero absoluto.")
        return {"resultado": _de_celsius(celsius, para)}

    tabela = UNIDADES[categoria]
    if de not in tabela or para not in tabela:
        raise ConversaoErro("Unidade não encontrada.")
    base = numero * tabela[de][2]
    return {"resultado": base / tabela[para][2]}
