import discord
from discord.ext import commands
import sqlite3
import os

# ---------------- CONFIG ----------------

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

DB_NAME = "points.db"

# ---------------- DATABASE ----------------

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS points (
    user_id INTEGER PRIMARY KEY,
    points INTEGER DEFAULT 0
)
""")
conn.commit()

# ---------------- LOGIC ----------------

def add_points(user_id, amount):
    cursor.execute("SELECT points FROM points WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()

    if result is None:
        cursor.execute(
            "INSERT INTO points (user_id, points) VALUES (?, ?)",
            (user_id, amount)
        )
    else:
        cursor.execute(
            "UPDATE points SET points = points + ? WHERE user_id = ?",
            (amount, user_id)
        )

    conn.commit()


def get_points(user_id):
    cursor.execute("SELECT points FROM points WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    return result[0] if result else 0

# ---------------- EVENTS ----------------

@bot.event
async def on_ready():
    print(f"✅ Бот запущен как {bot.user}")

# ---------------- COMMANDS ----------------

@bot.command()
async def выдать(ctx, member: discord.Member, amount: int):

    if amount <= 0:
        return await ctx.reply("❌ Укажи положительное число")

    add_points(member.id, amount)
    total = get_points(member.id)

    embed = discord.Embed(
        title="🎁 Начисление баллов",
        description=f"{member.mention} получает баллы!",
        color=discord.Color.green()
    )

    embed.set_thumbnail(
        url=member.avatar.url if member.avatar else member.default_avatar.url
    )

    embed.add_field(name="💰 Начислено", value=f"+{amount}", inline=True)
    embed.add_field(name="📊 Баланс", value=f"{total}", inline=True)

    embed.set_footer(text=f"Выдал: {ctx.author}")

    await ctx.reply(embed=embed)


@bot.command()
async def баллы(ctx, member: discord.Member = None):

    member = member or ctx.author
    points = get_points(member.id)

    embed = discord.Embed(
        title="💎 Баланс пользователя",
        color=discord.Color.blurple()
    )

    embed.set_thumbnail(
        url=member.avatar.url if member.avatar else member.default_avatar.url
    )

    embed.add_field(name="👤 Пользователь", value=member.mention, inline=True)
    embed.add_field(name="💰 Баллы", value=f"**{points}**", inline=True)

    embed.set_footer(text=f"Запросил: {ctx.author}")

    embed.set_author(
        name=str(member),
        icon_url=member.avatar.url if member.avatar else member.default_avatar.url
    )

    await ctx.reply(embed=embed)


@bot.command()
async def снять(ctx, member: discord.Member, amount: int):

    current = get_points(member.id)

    if current <= 0:
        return await ctx.reply("❌ У пользователя нет баллов")

    amount = min(amount, current)

    cursor.execute(
        "UPDATE points SET points = points - ? WHERE user_id = ?",
        (amount, member.id)
    )
    conn.commit()

    total = get_points(member.id)

    embed = discord.Embed(
        title="💸 Списание баллов",
        description=f"У {member.mention} сняты баллы",
        color=discord.Color.red()
    )

    embed.set_thumbnail(
        url=member.avatar.url if member.avatar else member.default_avatar.url
    )

    embed.add_field(name="📉 Списано", value=f"-{amount}", inline=True)
    embed.add_field(name="📊 Осталось", value=f"{total}", inline=True)

    embed.set_footer(text=f"Списал: {ctx.author}")

    await ctx.reply(embed=embed)


@bot.command()
async def лидеры(ctx):

    cursor.execute("SELECT user_id, points FROM points ORDER BY points DESC LIMIT 10")
    results = cursor.fetchall()

    if not results:
        return await ctx.reply("❌ Пока нет данных")

    embed = discord.Embed(
        title="🏆 Таблица лидеров",
        description="Топ игроков по баллам",
        color=discord.Color.gold()
    )

    medals = ["🥇", "🥈", "🥉"]
    lines = []

    for i, (user_id, points) in enumerate(results):

        member = ctx.guild.get_member(user_id)

        user_text = member.mention if member else f"<@{user_id}>"
        prefix = medals[i] if i < 3 else f"{i+1}."

        lines.append(f"{prefix} {user_text} — **{points}** 💰")

    embed.description = "\n".join(lines)

    embed.set_footer(text=f"Запросил: {ctx.author}")

    await ctx.reply(embed=embed)




# ---------------- START ---------------

bot.run("MTQ5OTUzODg4MDEzMzcyNjQ2OQ.GPVMT2.JPeCXTmWIjVRJgjJl8OUlTUAITwvrmGOIHQQWQ")