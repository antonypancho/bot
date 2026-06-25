import discord
from discord.ext import commands
import json
import os

# Configuración de Intents
intents = discord.Intents.default()
intents.message_content = True
intents.members = True 

bot = commands.Bot(command_prefix='!', intents=intents)

# Archivo donde guardaremos los saldos
ARCHIVO_SALDOS = "saldos.json"

# Función para cargar los datos del archivo JSON
def cargar_saldos():
    if os.path.exists(ARCHIVO_SALDOS):
        with open(ARCHIVO_SALDOS, "r") as archivo:
            return json.load(archivo)
    return {}

# Función para guardar los datos en el archivo JSON
def guardar_saldos(datos):
    with open(ARCHIVO_SALDOS, "w") as archivo:
        json.dump(datos, archivo, indent=4)

# Cargar los saldos al iniciar
saldos = cargar_saldos()

@bot.event
async def on_ready():
    print(f'¡Logueado exitosamente como {bot.user}!')

# Comando: !deposito <cantidad>
@bot.command()
async def deposito(ctx, cantidad: int):
    if cantidad <= 0:
        await ctx.send("❌ La cantidad debe ser mayor a 0.")
        return

    usuario_id = str(ctx.author.id)
    nombre = ctx.author.display_name

    # Si el usuario no existe en el registro, lo creamos
    if usuario_id not in saldos:
        saldos[usuario_id] = {"nombre": nombre, "saldo": 0}

    # Sumar la cantidad
    saldos[usuario_id]["saldo"] += cantidad
    saldos[usuario_id]["nombre"] = nombre 
    
    guardar_saldos(saldos)
    await ctx.send(f"✅ **{nombre}** ha depositado **{cantidad}**. Saldo actual: **{saldos[usuario_id]['saldo']}**")

# Comando: !saldo (Ordenado de mayor a menor con Total)
@bot.command()
async def saldo(ctx):
    if not saldos:
        await ctx.send("📭 Aún no hay depósitos registrados.")
        return

    # Ordenamos el diccionario de saldos
    saldos_ordenados = sorted(saldos.items(), key=lambda item: item[1]['saldo'], reverse=True)

    mensaje = "**💰 SALDOS ACTUALES (Ranking):**\n"
    
    for posicion, (user_id, data) in enumerate(saldos_ordenados, start=1):
        mensaje += f"{posicion}. **{data['nombre']}**: {data['saldo']}\n"

    # Calculamos la suma total de todos los saldos de los usuarios
    total_guild = sum(data['saldo'] for data in saldos.values())
    
    # Agregamos la línea final con el total general
    mensaje += f"\n🏰 **En La Guild**: {total_guild}"

    await ctx.send(mensaje)

# Comando: !addsaldo <@usuario> <cantidad> (SOLO ADMINISTRADORES)
@bot.command()
@commands.has_permissions(administrator=True)
async def addsaldo(ctx, miembro: discord.Member, cantidad: int):
    if cantidad <= 0:
        await ctx.send("❌ La cantidad a añadir debe ser mayor a 0.")
        return

    usuario_id = str(miembro.id)
    nombre = miembro.display_name

    if usuario_id not in saldos:
        saldos[usuario_id] = {"nombre": nombre, "saldo": 0}

    saldos[usuario_id]["saldo"] += cantidad
    guardar_saldos(saldos)

    await ctx.send(f"🛠️ El administrador **{ctx.author.display_name}** le ha añadido **{cantidad}** al saldo de **{nombre}**. Nuevo saldo: **{saldos[usuario_id]['saldo']}**")

@addsaldo.error
async def addsaldo_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("🛑 No tienes permisos de administrador para usar este comando.")

# Comando: !retirar <@usuario> <cantidad> (SOLO ADMINISTRADORES)
@bot.command()
@commands.has_permissions(administrator=True)
async def retirar(ctx, miembro: discord.Member, cantidad: int):
    if cantidad <= 0:
        await ctx.send("❌ La cantidad a retirar debe ser mayor a 0.")
        return

    usuario_id = str(miembro.id)
    nombre = miembro.display_name

    # Verificar si el usuario existe en el sistema
    if usuario_id not in saldos:
        await ctx.send(f"⚠️ **{nombre}** no tiene ningún saldo registrado en el sistema.")
        return

    # Verificar que tenga saldo suficiente para el retiro
    if saldos[usuario_id]["saldo"] < cantidad:
        await ctx.send(f"⚠️ **{nombre}** no tiene saldo suficiente. Su saldo actual es **{saldos[usuario_id]['saldo']}**.")
        return

    # Restar la cantidad
    saldos[usuario_id]["saldo"] -= cantidad
    guardar_saldos(saldos)

    await ctx.send(f"📉 El administrador **{ctx.author.display_name}** ha retirado **{cantidad}** del saldo de **{nombre}**. Nuevo saldo: **{saldos[usuario_id]['saldo']}**")

@retirar.error
async def retirar_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("🛑 No tienes permisos de administrador para usar este comando.")

# Comando: !reset (SOLO ADMINISTRADORES)
@bot.command()
@commands.has_permissions(administrator=True)
async def reset(ctx):
    # Vacía completamente el diccionario de saldos
    saldos.clear()
    guardar_saldos(saldos)
    
    await ctx.send("🧹 **Todos los saldos han sido reiniciados a cero de forma exitosa.**")

@reset.error
async def reset_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("🛑 No tienes permisos de administrador para usar este comando.")

# Comando: !comandoswow (Muestra la lista de comandos)
@bot.command()
async def comandoswow(ctx):
    mensaje = (
        "📜 **LISTA DE COMANDOS DEL BOT:** 📜\n\n"
        "**Para todos los usuarios:**\n"
        "🔹 `!deposito <cantidad>`: Añade la cantidad especificada a tu propio saldo.\n"
        "🔹 `!saldo`: Muestra el ranking general con los saldos de todos los miembros.\n"
        "🔹 `!comandoswow`: Muestra esta lista de comandos.\n\n"
        "**Solo para Administradores:**\n"
        "🔸 `!addsaldo @usuario <cantidad>`: Suma saldo manualmente a un usuario específico.\n"
        "🔸 `!retirar @usuario <cantidad>`: Resta saldo manualmente a un usuario específico.\n"
        "🔸 `!reset`: Borra todo el registro y reinicia los saldos de todos a cero."
    )
    await ctx.send(mensaje)

# Token del bot
bot.run('MTUxOTU1OTc1MjY5MzE5MDY4OA.GrwEQR.txT2Te30xYPbVDDCah9HdEk2R6NqFqv1Nh-3lI')