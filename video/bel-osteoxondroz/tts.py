"""Мадина овози (Edge TTS) билан ҳар бир саҳна учун овоз ёзиш. Матн лотинча."""
import asyncio, ssl, certifi, os, sys, json
certifi.where = lambda: "/root/.ccr/ca-bundle.crt"
import edge_tts

LINES = [
 "Belingiz tez-tez og'riydimi? Ertalab egilish qiyinmi? Bu bel osteoxondrozi belgisi bo'lishi mumkin.",
 "Umurtqalar orasida yumshoq disklar bor. Ular amortizator vazifasini bajaradi.",
 "Yillar o'tib, disk suvini yo'qotadi, yupqalashadi. Umurtqalar yaqinlashib, nerv qisiladi va og'riq paydo bo'ladi.",
 "Asosiy sabablari: uzoq o'tirish, og'ir yuk ko'tarish, kam harakat va ortiqcha vazn.",
 "Belgilari: beldagi og'riq, oyoqqa tarqaladigan og'riq, uvishish va harakat cheklanishi.",
 "Habibullo Shams klinikasida kineziterapiya, massaj, lazer va TEKAR terapiyasi og'riqni kamaytirib, harakatni tiklashga yordam beradi.",
 "Og'riqni kutib o'tirmang! Hoziroq qo'ng'iroq qiling. Jonga shifo ham oro!",
]
async def main():
    out = os.path.join(os.path.dirname(__file__), "audio")
    for i, t in enumerate(LINES, 1):
        c = edge_tts.Communicate(t, "uz-UZ-MadinaNeural", rate="-5%")
        sents = []
        with open(f"{out}/s{i}.mp3", "wb") as f:
            async for ch in c.stream():
                if ch["type"] == "audio":
                    f.write(ch["data"])
                elif ch["type"].endswith("Boundary"):
                    sents.append([ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]])
        json.dump(sents, open(f"{out}/s{i}.json", "w"), ensure_ascii=False)
asyncio.run(main())
