"""
Exodus System — Bot de Telegram
Versión asíncrona con python-telegram-bot 20+
"""

import logging
import os
import random
import string
from collections import defaultdict
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# ─── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("Exodus")

# ─── Estética ──────────────────────────────────────────────────────────────────
BORDER = "◈━━━━━━━━━━━━━━━━━━━━◈"

def banner(title: str) -> str:
    return f"{BORDER}\n\n  ✦ {title} ✦\n\n{BORDER}"

# ─── Tabla interna /query ───────────────────────────────────────────────────────
QUERY_TABLE = {
    "100001": ("Estados Unidos", "Visa",       "Chase Bank",          "Clásica"),
    "100002": ("Estados Unidos", "Mastercard", "Bank of America",     "Premium"),
    "100003": ("México",         "Visa",       "BBVA México",         "Clásica"),
    "100004": ("México",         "Mastercard", "Banamex",             "Empresarial"),
    "100005": ("Colombia",       "Visa",       "Bancolombia",         "Clásica"),
    "100006": ("Argentina",      "Mastercard", "Santander Río",       "Premium"),
    "100007": ("España",         "Visa",       "CaixaBank",           "Empresarial"),
    "100008": ("España",         "Mastercard", "BBVA España",         "Clásica"),
    "100009": ("Brasil",         "Visa",       "Itaú Unibanco",       "Premium"),
    "100010": ("Brasil",         "Mastercard", "Bradesco",            "Clásica"),
    "100011": ("Chile",          "Visa",       "Banco de Chile",      "Empresarial"),
    "100012": ("Perú",           "Mastercard", "BCP",                 "Clásica"),
    "100013": ("Venezuela",      "Visa",       "Banesco",             "Clásica"),
    "100014": ("Ecuador",        "Mastercard", "Banco Pichincha",     "Premium"),
    "100015": ("Canadá",         "Visa",       "TD Bank",             "Empresarial"),
    "100016": ("Reino Unido",    "Mastercard", "HSBC UK",             "Premium"),
    "100017": ("Alemania",       "Visa",       "Deutsche Bank",       "Empresarial"),
    "100018": ("Francia",        "Mastercard", "BNP Paribas",         "Clásica"),
    "100019": ("Italia",         "Visa",       "UniCredit",           "Premium"),
    "100020": ("Australia",      "Mastercard", "Commonwealth Bank",   "Empresarial"),
    "200001": ("Japón",          "Visa",       "Mizuho Bank",         "Premium"),
    "200002": ("China",          "Mastercard", "ICBC",                "Empresarial"),
    "200003": ("India",          "Visa",       "HDFC Bank",           "Clásica"),
}

PAISES_RAND  = ["Estados Unidos","México","Colombia","Argentina","España","Brasil","Chile"]
TIPOS_RAND   = ["Visa","Mastercard","Amex","Discover"]
BANCOS_RAND  = ["CitiBank","Wells Fargo","HSBC","Santander","Scotiabank","Barclays"]
NIVELES_RAND = ["Clásica","Premium","Empresarial","Platino"]

def query_lookup(id_str: str) -> dict:
    if id_str in QUERY_TABLE:
        pais, tipo, banco, nivel = QUERY_TABLE[id_str]
    else:
        seed = int(id_str) % 100
        random.seed(seed)
        pais  = random.choice(PAISES_RAND)
        tipo  = random.choice(TIPOS_RAND)
        banco = random.choice(BANCOS_RAND)
        nivel = random.choice(NIVELES_RAND)
        random.seed()  # reset seed
    return {"pais": pais, "tipo": tipo, "banco": banco, "nivel": nivel}

# ─── Datos /address ─────────────────────────────────────────────────────────────
STREETS_US = [
    "Oak Street","Maple Avenue","Cedar Lane","Pine Road","Elm Street",
    "Washington Blvd","Lincoln Drive","Jefferson Ave","Madison Court","Monroe Way",
    "Sunset Boulevard","Willow Creek Rd","Riverside Drive","Highland Ave","Lakeview Dr",
    "Hillcrest Road","Forest Lane","Meadow Brook Dr","Valley View Rd","Orchard St",
    "Broadway","Park Avenue","5th Avenue","Main Street","Church Street",
    "Spring Valley Rd","Greenwood Ave","Birchwood Dr","Stonegate Ln","Harbor View Dr",
    "Clearwater Blvd","Rolling Hills Rd","Foxglove Ln","Thornwood Dr","Copper Ridge Rd",
    "Silver Creek Dr","Bluestone Ave","Ironwood Ct","Sandstone Way","Whispering Pines",
    "Coventry Lane","Ashford Drive","Bellmont Ave","Crestwood Blvd","Dunmore Road",
    "Eastgate Dr","Fairview Ave","Glenwood Rd","Hampton Court","Ivy League Ln",
]
CITIES_US  = [
    "Los Angeles","New York","Chicago","Houston","Phoenix","San Antonio","San Diego",
    "Dallas","Jacksonville","Austin","Fort Worth","Columbus","San Francisco","Charlotte",
    "Indianapolis","Seattle","Denver","Nashville","Portland","Las Vegas",
]
STATES_US  = [
    "CA","NY","TX","FL","IL","PA","OH","GA","NC","MI",
    "NJ","VA","WA","AZ","MA","TN","IN","MO","MD","WI",
]
ZIPS_US    = [
    "90210","10001","60601","77001","85001","78201","92101","75201","32099","73301",
    "76101","43085","94102","28201","46201","98101","80201","37201","97201","89101",
]

STREETS_MX = [
    "Insurgentes Sur","Paseo de la Reforma","Av. Revolución","Av. Juárez",
    "Calle Madero","Av. Hidalgo","Calle Morelos","Av. Independencia","Calle Guerrero",
    "Blvd. Miguel Alemán","Av. Lázaro Cárdenas","Calle Allende","Av. 20 de Noviembre",
    "Calle Obregón","Av. López Mateos","Circuito Interior","Eje Central","Periférico Sur",
    "Calzada de Tlalpan","Av. Universidad",
]
CITIES_MX  = [
    "Ciudad de México","Guadalajara","Monterrey","Puebla","Tijuana","León",
    "Juárez","Mérida","Cancún","Querétaro","San Luis Potosí","Aguascalientes",
    "Hermosillo","Mexicali","Culiacán","Acapulco","Torreón","Chihuahua","Morelia","Oaxaca",
]
ZIPS_MX    = [
    "06600","44100","64000","72000","22000","37000","32000","97000",
    "77500","76000","78000","20000","83000","21000","80000","39300",
    "27000","31000","58000","68000",
]

def gen_address(pais_code: str) -> str:
    pais_code = pais_code.lower().strip()
    num = random.randint(100, 9999)
    if pais_code == "mx":
        calle  = random.choice(STREETS_MX)
        ciudad = random.choice(CITIES_MX)
        cp     = random.choice(ZIPS_MX)
        return f"{num} {calle}\n{ciudad}, México  C.P. {cp}"
    else:  # default USA
        calle  = random.choice(STREETS_US)
        ciudad = random.choice(CITIES_US)
        estado = random.choice(STATES_US)
        cp     = random.choice(ZIPS_US)
        return f"{num} {calle}\n{ciudad}, {estado}  {cp}\nUnited States"

# ─── Algoritmo Luhn (/make) ──────────────────────────────────────────────────────
def luhn_checksum(number: str) -> int:
    """Calcula el dígito verificador Luhn para un número de 15 dígitos."""
    digits = [int(d) for d in number]
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]
    total = sum(odd_digits)
    for d in even_digits:
        total += sum(divmod(d * 2, 10))
    return (10 - (total % 10)) % 10

def gen_card(prefijo: str, mes: str, anio: str, cvv: str) -> dict:
    # Completar hasta 15 dígitos con dígitos aleatorios
    if len(prefijo) < 15:
        faltan = 15 - len(prefijo)
        relleno = "".join([str(random.randint(0, 9)) for _ in range(faltan)])
        base15 = prefijo + relleno
    else:
        base15 = prefijo[:15]

    check = luhn_checksum(base15)
    numero = base15 + str(check)
    # Formato agrupado 4-4-4-4
    formateado = f"{numero[0:4]} {numero[4:8]} {numero[8:12]} {numero[12:16]}"

    # Mes/año por defecto: fecha futura aleatoria
    if not mes or not anio:
        mes  = str(random.randint(1, 12)).zfill(2)
        anio = str(random.randint(26, 30))
    else:
        mes  = mes.zfill(2)
        anio = anio[-2:] if len(anio) == 4 else anio

    # CVV por defecto
    if not cvv:
        cvv = "".join([str(random.randint(0, 9)) for _ in range(3)])

    return {"numero": formateado, "mes": mes, "anio": anio, "cvv": cvv}

# ─── Historial en memoria ─────────────────────────────────────────────────────────
user_history: dict[int, list[str]] = defaultdict(list)

def save_to_history(chat_id: int, entry: str):
    hist = user_history[chat_id]
    hist.append(entry)
    user_history[chat_id] = hist[-3:]  # guardar solo los últimos 3

# ═══════════════════════════════════════════════════════════════════════════════
#  HANDLERS
# ═══════════════════════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        f"{BORDER}\n\n"
        "  ✦ 𝗘𝘅𝗼𝗱𝘂𝘀 𝗦𝘆𝘀𝘁𝗲𝗺 ✦\n\n"
        f"{BORDER}\n\n"
        "▸ Módulo de Consulta\n"
        "  /query <id>\n\n"
        "▸ Módulo de Direcciones\n"
        "  /address <país>\n\n"
        "▸ Módulo de Generación\n"
        "  /make <prefijo>|<mes>|<año>|<código>\n\n"
        "▸ Módulo de Perfil\n"
        "  /profile\n\n"
        f"{BORDER}"
    )
    await update.message.reply_text(msg)


async def query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            f"{BORDER}\n\n⚠  Uso: /query <id>\n   ID de 6 a 8 dígitos\n\n{BORDER}"
        )
        return

    id_str = context.args[0].strip()
    if not id_str.isdigit() or not (6 <= len(id_str) <= 8):
        await update.message.reply_text(
            f"{BORDER}\n\n✘  ID inválido.\n   Debe ser numérico, 6–8 dígitos.\n\n{BORDER}"
        )
        return

    data = query_lookup(id_str)
    source = "✔ Registro encontrado" if id_str in QUERY_TABLE else "◎ Generado aleatoriamente"

    msg = (
        f"{BORDER}\n\n"
        "  ✦ 𝗖𝗼𝗻𝘀𝘂𝗹𝘁𝗮 𝗱𝗲 𝗜𝗗 ✦\n\n"
        f"{BORDER}\n\n"
        f"  🔹 ID        : {id_str}\n"
        f"  🔹 País      : {data['pais']}\n"
        f"  🔹 Tipo      : {data['tipo']}\n"
        f"  🔹 Banco     : {data['banco']}\n"
        f"  🔹 Nivel     : {data['nivel']}\n\n"
        f"  ◦ Estado : {source}\n\n"
        f"{BORDER}"
    )
    await update.message.reply_text(msg)


async def address(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pais_code = context.args[0] if context.args else "us"
    direccion = gen_address(pais_code)
    nombre_pais = "México" if pais_code.lower() == "mx" else "Estados Unidos"

    msg = (
        f"{BORDER}\n\n"
        "  ✦ 𝗗𝗶𝗿𝗲𝗰𝗰𝗶ó𝗻 𝗚𝗲𝗻𝗲𝗿𝗮𝗱𝗮 ✦\n\n"
        f"{BORDER}\n\n"
        f"  🌐 País : {nombre_pais}\n\n"
        f"  📍 {direccion}\n\n"
        f"{BORDER}"
    )
    await update.message.reply_text(msg)


async def make(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = " ".join(context.args).strip() if context.args else ""
    partes = raw.split("|")
    prefijo = partes[0].strip() if partes else ""

    if not prefijo or not prefijo.isdigit() or not (6 <= len(prefijo) <= 8):
        await update.message.reply_text(
            f"{BORDER}\n\n"
            "⚠  Uso: /make <prefijo>|<mes>|<año>|<cvv>\n"
            "   • prefijo: 6–8 dígitos  (obligatorio)\n"
            "   • mes/año/cvv son opcionales\n\n"
            f"{BORDER}"
        )
        return

    mes  = partes[1].strip() if len(partes) > 1 else ""
    anio = partes[2].strip() if len(partes) > 2 else ""
    cvv  = partes[3].strip() if len(partes) > 3 else ""

    card = gen_card(prefijo, mes, anio, cvv)
    entrada = f"{card['numero']} | {card['mes']}/{card['anio']} | {card['cvv']}"
    save_to_history(update.effective_chat.id, entrada)

    msg = (
        f"{BORDER}\n\n"
        "  ✦ 𝗧𝗮𝗿𝗷𝗲𝘁𝗮 𝗚𝗲𝗻𝗲𝗿𝗮𝗱𝗮 ✦\n\n"
        f"{BORDER}\n\n"
        f"  💳  {card['numero']}\n\n"
        f"  📅 Venc.  : {card['mes']}/{card['anio']}\n"
        f"  🔐 CVV    : {card['cvv']}\n\n"
        f"{BORDER}"
    )
    await update.message.reply_text(msg)


async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    historial = user_history.get(chat_id, [])

    if not historial:
        items = "  ◦ Sin registros aún.\n  Usa /make para generar."
    else:
        items = "\n".join(
            f"  [{i+1}] {entry}" for i, entry in enumerate(reversed(historial))
        )

    msg = (
        f"{BORDER}\n\n"
        "  ✦ 𝗣𝗲𝗿𝗳𝗶𝗹 𝗱𝗲 𝗨𝘀𝘂𝗮𝗿𝗶𝗼 ✦\n\n"
        f"{BORDER}\n\n"
        f"  🆔 Chat ID : {chat_id}\n\n"
        "  ▸ Últimas generaciones:\n\n"
        f"{items}\n\n"
        f"{BORDER}"
    )
    await update.message.reply_text(msg)


# ═══════════════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    token = os.environ.get("BOT_TOKEN")
    if not token:
        raise RuntimeError("Variable de entorno BOT_TOKEN no definida.")

    logger.info("Iniciando Exodus System...")
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start",   start))
    app.add_handler(CommandHandler("query",   query))
    app.add_handler(CommandHandler("address", address))
    app.add_handler(CommandHandler("make",    make))
    app.add_handler(CommandHandler("profile", profile))

    logger.info("Bot activo. Escuchando actualizaciones...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
