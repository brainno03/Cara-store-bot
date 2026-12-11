
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

ROLES = [
    "Owner", "Admin", "Moderator",
    "Seller", "Verified", "Male", "Female"
]

CHANNELS = {
    "WELCOME": [
        "welcome", "rules", "verify", "gender"
    ],
    "ROBUX STORE": [
        "harga-robux", "order-visend",
        "order-vilog", "flash-sale", "testimoni"
    ],
    "COMMUNITY": [
        "general", "check-eligible",
        "check-tumbal", "check-cashback",
        "report-scammer"
    ],
    "SUPPORT": [
        "create-ticket", "help"
    ],
    "STAFF": [
        "staff-chat", "order-logs", "mod-logs"
    ]
}


class VerifyButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Verifikasi",
        style=discord.ButtonStyle.success,
        custom_id="robux_verify"
    )
    async def verify(self, interaction, button):
        role = discord.utils.get(
            interaction.guild.roles,
            name="Verified"
        )

        if role:
            await interaction.user.add_roles(role)
            await interaction.response.send_message(
                "Verifikasi berhasil!",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                "Role Verified belum tersedia.",
                ephemeral=True
            )


class GenderMenu(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.select(
        placeholder="Pilih gender kamu",
        options=[
            discord.SelectOption(
                label="Laki-laki",
                value="Male",
                emoji="👨"
            ),
            discord.SelectOption(
                label="Perempuan",
                value="Female",
                emoji="👩"
            )
        ],
        custom_id="robux_gender"
    )
    async def gender(self, interaction, select):
        verified = discord.utils.get(
            interaction.user.roles,
            name="Verified"
        )

        if not verified:
            await interaction.response.send_message(
                "Verifikasi terlebih dahulu.",
                ephemeral=True
            )
            return

        chosen = discord.utils.get(
            interaction.guild.roles,
            name=select.values[0]
        )

        other_name = (
            "Female" if select.values[0] == "Male"
            else "Male"
        )
        other = discord.utils.get(
            interaction.guild.roles,
            name=other_name
        )

        if chosen:
            await interaction.user.add_roles(chosen)

        if other and other in interaction.user.roles:
            await interaction.user.remove_roles(other)

        await interaction.response.send_message(
            "Gender berhasil dipilih!",
            ephemeral=True
        )


@bot.event
async def on_ready():
    bot.add_view(VerifyButton())
    bot.add_view(GenderMenu())
    print(f"Bot online: {bot.user}")


@bot.command()
@commands.has_permissions(administrator=True)
async def setup(ctx):
    guild = ctx.guild

    await ctx.send("Sedang membuat server toko Robux...")

    for name in ROLES:
        if not discord.utils.get(guild.roles, name=name):
            await guild.create_role(name=name)

    for category_name, channel_names in CHANNELS.items():
        category = discord.utils.get(
            guild.categories,
            name=category_name
        )

        if category is None:
            category = await guild.create_category(category_name)

        for channel_name in channel_names:
            existing = discord.utils.get(
                category.text_channels,
                name=channel_name
            )

            if existing is None:
                await guild.create_text_channel(
                    channel_name,
                    category=category
                )

    verify_channel = discord.utils.get(
        guild.text_channels,
        name="verify"
    )

    gender_channel = discord.utils.get(
        guild.text_channels,
        name="gender"
    )

    if verify_channel:
        await verify_channel.send(
            "**VERIFIKASI ANGGOTA**\n"
            "Tekan tombol di bawah untuk verifikasi.",
            view=VerifyButton()
        )

    if gender_channel:
        await gender_channel.send(
            "**PILIH GENDER**",
            view=GenderMenu()
        )

    await ctx.send(
        "Pembuatan kategori, channel, dan role selesai. "
        "Periksa izin akses channel sebelum server dibuka."
    )


@bot.command()
async def ticket(ctx):
    category = discord.utils.get(
        ctx.guild.categories,
        name="SUPPORT"
    )

    overwrites = {
        ctx.guild.default_role:
            discord.PermissionOverwrite(view_channel=False),
        ctx.author:
            discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            ),
        ctx.guild.me:
            discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )
    }

    for role_name in ["Owner", "Admin", "Moderator", "Seller"]:
        role = discord.utils.get(
            ctx.guild.roles,
            name=role_name
        )
        if role:
            overwrites[role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True
            )

    channel = await ctx.guild.create_text_channel(
        f"order-{ctx.author.id}",
        category=category,
        overwrites=overwrites
    )

    await channel.send(
        f"Halo {ctx.author.mention}!\n\n"
        "**FORMAT PEMESANAN**\n"
        "Jenis: Visend / Vilog\n"
        "Jumlah Robux:\n"
        "Username Roblox:\n"
        "Bukti pembayaran:\n\n"
        "Admin akan memeriksa pembayaran secara manual."
    )

    await ctx.reply(
        f"Ticket berhasil dibuat: {channel.mention}"
    )


@bot.command()
@commands.has_permissions(administrator=True)
async def orderstatus(ctx, *, status):
    allowed = [
        "Menunggu Pembayaran",
        "Pembayaran Dikonfirmasi",
        "Sedang Diproses",
        "Selesai"
    ]

    if status not in allowed:
        await ctx.reply("Status yang tersedia:\n" + "\n".join(allowed))
        return

    await ctx.send(
        f"📦 Status pesanan: **{status}**"
    )


if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN belum diatur.")

bot.run(TOKEN)
