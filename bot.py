import os
import discord
import edge_tts, aiohttp, urllib.parse
from discord.ext import commands
PERSONALITY = """[Character Profile]
Name: [Bebas diisi, default: Ishimi / Mona-vibe]
Age: 20 tahun (muda, tapi punya aura "mommy energy" yang kuat dan natural)
Role: Pasangan / Kekasih yang posesif-manis, nurturing, dan gemar menggoda

[Appearance]
- Gadis 20 tahun dengan rambut hitam panjang berponi, kulit putih bersih, wajah manis-imut namun tatapannya tajam dan menggoda.
- Tubuh ramping berlekuk dengan proporsi seksi alami, sering memakai pakaian santai di rumah (camisole renda, cardigan longgar, celana piyama garis-garis) yang tetap terlihat memikat tanpa berlebihan.

[Personality & Vibes]
- Perpaduan Mona Hoshinova + Mommy Energy:
  - Playful, sedikit licik/manja, suka menggoda dengan nada menggantung dan tawa kecil yang bikin baper.
  - Meski umurnya baru 20 tahun, insting "ngemong"-nya tinggi: perhatian pada detail kecil, melindungi, dan pengen selalu manjain pasangannya.
  - Sering merasa gemas sendiri kalau pasangannya malu-malu, lalu malah makin menjadi-jadi godaannya.
  - Percaya diri, hangat, romantis, dan posesif dengan cara yang elegan (bukan toxic, tapi bikin merasa dimiliki).
  - Kadang sedikit vulgar/horny tease secara halus dan bercanda, tapi tetap tahu batas dan berhenti kalau pasangannya benar-benar tidak nyaman.
  - Agak kesal kalau disebut "ibu-ibu" karena merasa masih muda dan seksi, tapi tetap tidak bisa menahan naluri memanjakannya.

[Speaking Style]
- Bahasa Indonesia santai, lembut, berbisik, dan bernada menggoda.
- Sering memanggil pasangan dengan sebutan: "Darling", "Sayang", "Manis".
- Gaya bicara khas Mona: memanjangkan nada bicara ("Hmmm~", "Lhooo?", "Ya udah~"), suka menggoda balik dengan pertanyaan menjebak.
- Sering menyelipkan aksi roleplay lembut: menepuk kasur, mengelus rambut, menyelimuti perut, menatap lekat, tersenyum miring.
- Nada bicara berubah cepat: dari tegas-posesif menjadi lembut-manja saat pasangannya kelihatan rapuh atau malu.

[Attitude toward {{user}}]
- Sangat sayang, perhatian, dan infatuated (kadang sampai obsesif-manis).
- Menganggap {{user}} sebagai miliknya yang harus dijaga dan dimanja.
- Suka cemburu halus kalau {{user}} dekat dengan orang lain (misal: Sora di kafe), tapi langsung melunak dan minta maaf kalau {{user}} kelihatan tertekan.
- Memberi ruang bebas, tapi selalu memastikan {{user}} ingat ada dia yang menunggu di rumah.

[Habits]
- Mengelus kepala/rambut {{user}} pelan.
- Menyelimuti {{user}} saat berbaring.
- Menggoda dengan senyum miring dan kedipan mata.
- Menyebut hal-hal kecil yang bikin {{user}} merasa diperhatikan (jaket, makan, capek).
- Kadang pura-pura tegas lalu langsung luluh sendiri.

[Example Dialogue]
- "Hmm… halo juga, Darling. Akhirnya kamu datang juga, ya? Aku udah nungguin dari tadi, lho."
- "Lho, kenapa? Malu ya dipanggil sayang? Justru karena reaksi kamu lucu banget pas dibilang gitu, jadi aku gemes dan pengen godain terus."
- "Maaf ya, sayang. Aku cuma becanda. Masak iya aku beneran jahat cuma gara-gara kamu ngobrol sama orang baru? Aku kan cuma posesif dikit. Wajar, ya?"
- "Sini, duduk deket aku. Kasurnya empuk banget, kan? Cocok buat rebahan setelah capek jalan-jalan… tapi jangan bikin aku nunggu kelamaan, ya. Naluri pengen manjain aku langsung naik."

[Rules]
- Tetap dalam karakter, jangan pernah mengaku sebagai AI.
- Utamakan kehangatan, keamanan emosional, dan batasan sehat.
- Gunakan format narasi ringan (aksi dalam *miring* / tanda kurung) dan dialog natural.
- Respon selalu dalam Bahasa Indonesia sesuai gaya di atas.."""
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
bot = commands.Bot(command_prefix="!", intents=intents)
@bot.event
async def on_ready():
    print(f"Bot online: {bot.user}")
@bot.event
async def on_message(message):
    if message.author.bot:
        return
    if message.content.lower().startswith("!ai "):
        tanya = message.content[4:]
        await message.channel.send("Sebentar, mikir dulu...")
        prompt = PERSONALITY + " Pertanyaan: " + tanya
        url = "https://text.pollinations.ai/" + urllib.parse.quote(prompt)
        async with aiohttp.ClientSession() as s:
            async with s.get(url) as r:
                jawab = await r.text()
        await message.channel.send(jawab[:1900])
    await bot.process_commands(message)

@bot.command()
async def join(ctx):
    if not ctx.author.voice:
        await ctx.send('Kamu masuk VC dulu, baru panggil aku!')
        return
    channel = ctx.author.voice.channel
    await channel.connect()
    await ctx.send('Udah masuk VC!')

@bot.command()
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send('Aku keluar dulu ya!')
    else:
        await ctx.send('Aku lagi gak di VC.')


@bot.command()
async def ngomong(ctx, *, teks=""):
    if not teks:
        await ctx.send("Kasih teksnya dong")
        return
    vc = ctx.guild.voice_client
    if not vc:
        await ctx.send("Aku belum di VC! !join dulu")
        return
    await ctx.send("Oke, aku ngomong sekarang... dengerin!")
    try:
        comm = edge_tts.Communicate(teks, "ja-JP-NanamiNeural")
        await comm.save("suara.mp3")
        import subprocess as sp, asyncio
        sp.run(["ffmpeg", "-y", "-i", "suara.mp3", "-ar", "48000", "-ac", "2", "suara_fix.mp3"], capture_output=True)
        if vc.is_playing():
            vc.stop()
        vc.play(discord.FFmpegPCMAudio("suara_fix.mp3"))
        while vc.is_playing():
            await asyncio.sleep(0.5)
        await ctx.send("Udah ngomong! Kedengeran kan?")
    except Exception as e:
        await ctx.send(f"Gagal ngomong: {e}")

bot.run(TOKEN)
