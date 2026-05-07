# =========================================================
# BOT TELEGRAM AFILIADO AUTOMÁTICO
# =========================================================
# FUNÇÕES:
# ✅ Recebe link de afiliado
# ✅ Pega título do produto
# ✅ Pega imagem
# ✅ Detecta preços automaticamente
# ✅ Organiza preço antigo e promocional
# ✅ Cria mensagem formatada
# ✅ Envia foto + legenda pronta
# =========================================================

import re
import requests

from bs4 import BeautifulSoup

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# =========================================================
# TOKEN TELEGRAM
# =========================================================

TOKEN = "8645852032:AAH6hqD20Hwkj4UqrO_H5rkNschCUxZRizI"

# =========================================================
# PEGAR DADOS DO PRODUTO
# =========================================================

def pegar_dados_produto(link):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    resposta = requests.get(
        link,
        headers=headers,
        timeout=15
    )

    soup = BeautifulSoup(
        resposta.text,
        "html.parser"
    )

    # -----------------------------------------------------
    # TÍTULO
    # -----------------------------------------------------

    titulo = "Produto em promoção"

    meta_title = soup.find(
        "meta",
        property="og:title"
    )

    if meta_title:

        titulo = meta_title.get(
            "content",
            titulo
        )

    # -----------------------------------------------------
    # IMAGEM
    # -----------------------------------------------------

    imagem = None

    meta_img = soup.find(
        "meta",
        property="og:image"
    )

    if meta_img:

        imagem = meta_img.get("content")

    # -----------------------------------------------------
    # PREÇOS
    # -----------------------------------------------------

    preco = "R$99,90"
    preco_antigo = "R$149,90"

    texto_pagina = soup.get_text()

    encontrados = re.findall(
        r'R\$\s?\d+[.,]?\d*',
        texto_pagina
    )

    # Remove preços duplicados
    encontrados_unicos = []

    for p in encontrados:

        if p not in encontrados_unicos:
            encontrados_unicos.append(p)

    valores = []

    for valor in encontrados_unicos:

        numero = valor.replace("R$", "")
        numero = numero.replace(".", "")
        numero = numero.replace(",", ".")
        numero = numero.strip()

        try:

            valores.append(
                (float(numero), valor)
            )

        except:
            pass

    # -----------------------------------------------------
    # ORGANIZAR PREÇOS
    # -----------------------------------------------------

    if len(valores) >= 2:

        valores.sort()

        # Menor preço = promoção
        preco = valores[0][1]

        # Maior preço = preço antigo
        preco_antigo = valores[-1][1]

    elif len(valores) == 1:

        preco = valores[0][1]

    return {
        "titulo": titulo,
        "imagem": imagem,
        "preco": preco,
        "preco_antigo": preco_antigo
    }

# =========================================================
# GERAR MENSAGEM
# =========================================================

def gerar_mensagem(produto, link):

    mensagem = f"""
🚨 {produto['titulo']}

💸 De: {produto['preco_antigo']}

🛍️ Por: {produto['preco']}

🛒 Compre aqui 👉 {link}

⚠️ Promoção sujeita à alteração de preço e estoque do site
"""

    return mensagem

# =========================================================
# START
# =========================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    texto = """
🤖 BOT AFILIADO ONLINE

Envie um link de afiliado
e eu criarei automaticamente:

✅ Foto do produto
✅ Nome do produto
✅ Preço promocional
✅ Mensagem pronta
"""

    await update.message.reply_text(texto)

# =========================================================
# RECEBER LINK
# =========================================================

async def receber_link(update: Update, context: ContextTypes.DEFAULT_TYPE):

    texto = update.message.text

    regex = r"(https?://[^\s]+)"

    resultado = re.search(
        regex,
        texto
    )

    if not resultado:

        await update.message.reply_text(
            "❌ Envie um link válido."
        )

        return

    link = resultado.group(0)

    await update.message.reply_text(
        "🔎 Analisando produto..."
    )

    try:

        produto = pegar_dados_produto(link)

        mensagem = gerar_mensagem(
            produto,
            link
        )

        # -------------------------------------------------
        # ENVIAR FOTO + LEGENDA
        # -------------------------------------------------

        if produto["imagem"]:

            await update.message.reply_photo(
                photo=produto["imagem"],
                caption=mensagem
            )

        else:

            await update.message.reply_text(
                mensagem
            )

    except Exception as erro:

        await update.message.reply_text(
            f"❌ Erro:\n{erro}"
        )

# =========================================================
# INICIAR BOT
# =========================================================

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(
    CommandHandler("start", start)
)

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        receber_link
    )
)

print("✅ BOT ONLINE")

app.run_polling()