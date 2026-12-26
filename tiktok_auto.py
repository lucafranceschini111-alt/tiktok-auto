#!/usr/bin/env python3
"""Crea un video verticale da un prompt e lo pubblica su TikTok tramite Buffer.

  python tiktok_auto.py crea      genera output/video.mp4 e output/post.json
  python tiktok_auto.py pubblica  mette online il video e lo invia a Buffer
  python tiktok_auto.py stile     dice se oggi tocca a "riprese" o "disegni"
  python tiktok_auto.py verifica  controlla chiave Buffer e canale TikTok
"""
import hashlib, json, os, re, subprocess, sys, time, wave
from pathlib import Path

import requests

from musica import crea_musica

BASE = Path(__file__).resolve().parent
OUT = BASE / "output"
VOCI = BASE / "voci"
STORICO = BASE / "storico.json"
CFG = json.loads((BASE / "config.json").read_text(encoding="utf-8"))
W, H, FPS = 1080, 1920, 30
PAUSA = 0.12  # secondi di silenzio dopo ogni scena

URL_VOCE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
FILE_VOCE = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5",
             "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}
# voce più presente: via i rimbombi, più chiarezza, volume compatto
SUONO = "highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-1.5"


def chiave(nome):
    v = os.environ.get(nome, "").strip()
    if not v:
        sys.exit(f"Manca la chiave {nome}: vedi README.md")
    return v


def esegui(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"Errore in {cmd[0]}:\n{r.stderr[-2000:]}")
    return r.stdout


# ---------- 1. testo ----------
def valida(d):
    scene = [s for s in d["scene"] if s["testo"].strip()]
    if not 3 <= len(scene) <= 15:
        raise ValueError(f"numero di scene non valido: {len(scene)}")
    return {"titolo": d["titolo"].strip(), "descrizione": d["descrizione"].strip(),
            "animale": d.get("animale", "").strip().lower(),
            "da_evitare": [x.strip().lower() for x in d.get("da_evitare", []) if x.strip()], "hashtag": d.get("hashtag", []), "scene": scene}


def scrivi_testo(tipo):
    storico = json.loads(STORICO.read_text(encoding="utf-8"))
    parole = int(CFG["durata_secondi"] * 3.1)
    scelta = ("Il video usa disegni creati apposta: vanno bene anche animali rari, abissali o notturni, purché riconoscibili." if tipo == "disegni" else
              "Il video usa vere riprese di repertorio: scegli un animale filmatissimo (es. cane, gatto, elefante, leone, delfino, gufo, cavallo).")
    richiesta = f"""Scrivi il testo di un video TikTok in {CFG['lingua']}.
Tema del canale: {CFG['prompt']}
Titolo, descrizione, hashtag e testo delle scene devono essere tutti in {CFG['lingua']}.
Scegli UN argomento specifico, diverso da questi già usati: {[s['titolo'] for s in storico[-60:]]}
Regole: circa {parole} parole in totale, divise in 8-11 scene.
Ogni scena è UNA frase breve (al massimo due brevissime): a ogni scena cambia l'immagine, quindi il ritmo è veloce.
Il testo viene letto ad alta voce da un narratore energico: scrivilo per tenere incollati allo schermo.
- Prima frase: massimo 12 parole, il fatto più assurdo detto subito, come una cosa che non può essere vera.
  Mai iniziare con "Did you know", "Have you ever", "Discover", "Welcome" o "Today".
- Parla direttamente a chi guarda ("you"), con parole semplici e frasi da 4 a 12 parole.
- A metà video riaccendi la curiosità con una frase che promette qualcosa di ancora più strano, poi mantienila.
- Alterna domande brevi, risposte secche ed esclamazioni. Usa "!" nei momenti forti (3-5 volte) e "..." prima di una rivelazione (al massimo 2).
- Il fatto più sorprendente dopo il primo va nell'ultima scena. L'ultima frase deve ricollegarsi alla prima.
  Niente saluti, niente "follow for more", niente morale finale.
Solo fatti veri e verificabili: se non sei sicuro, non scriverlo, e non esagerare i fatti per fare effetto.
Niente emoji nel testo parlato e numeri scritti in lettere. {scelta} "animale" è il suo nome comune in INGLESE, una o due parole (es. "octopus").
"da_evitare": da 3 a 8 nomi in INGLESE di animali simili che non devono comparire (es. per "cat": lion, tiger, dog).
Per ogni scena dai "ricerca": 2-3 parole in INGLESE che iniziano con quel nome e descrivono cosa
si vede (es. "octopus swimming").
Per ogni scena dai anche "disegno": 20-35 parole in INGLESE che descrivono un'illustrazione realistica di quello
che la frase racconta. Un solo soggetto grande e ben visibile, cosa fa, dove si trova, che luce c'è, da che distanza lo vediamo.
Ripeti in ogni disegno le stesse caratteristiche dell'animale (specie, colore), cambia ogni volta inquadratura e ambiente.
Mai scritte, numeri, schemi, frecce, persone riconoscibili, sangue o ferite.
"descrizione": una frase con le parole che uno scriverebbe nella ricerca di TikTok per trovare questo argomento
(es. "Why do octopuses have three hearts?"), poi una domanda breve e concreta a cui viene voglia di rispondere nei commenti."""
    stringa = {"type": "STRING"}
    schema = {"type": "OBJECT", "required": ["titolo", "descrizione", "animale", "da_evitare", "hashtag", "scene"], "properties": {
        "titolo": stringa, "descrizione": stringa, "animale": stringa, "da_evitare": {"type": "ARRAY", "items": stringa}, "hashtag": {"type": "ARRAY", "items": stringa},
        "scene": {"type": "ARRAY", "items": {"type": "OBJECT", "required": ["testo", "ricerca", "disegno"],
                                             "properties": {"testo": stringa, "ricerca": stringa, "disegno": stringa}}}}}
    modelli = [CFG["modello_gemini"], "gemini-flash-lite-latest"]  # il secondo se il primo è sovraccarico
    errore = None
    for tentativo in range(8):
        if tentativo:
            time.sleep(min(5 * tentativo, 30))
        modello = modelli[tentativo % 2]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{modello}:generateContent"
        try:
            r = requests.post(url, timeout=60, headers={"x-goog-api-key": chiave("GEMINI_API_KEY")}, json={
                "contents": [{"parts": [{"text": richiesta}]}],
                "generationConfig": {"responseMimeType": "application/json", "responseSchema": schema}})
            if r.status_code in (400, 401, 403, 404) and modello == modelli[0]:
                sys.exit(f"Gemini ha rifiutato la richiesta ({r.status_code}): {r.text[:500]}")
            r.raise_for_status()
            parti = r.json()["candidates"][0]["content"]["parts"]
            return valida(json.loads("".join(p.get("text", "") for p in parti if not p.get("thought"))))
        except (requests.RequestException, KeyError, IndexError, ValueError) as e:
            errore = e
            print(f"Gemini, tentativo {tentativo + 1} ({modello}) fallito: {type(e).__name__} {str(e)[:60]}")
    sys.exit(f"Impossibile generare il testo: {errore}")


# ---------- 2. voce ----------
def durata_wav(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


def scarica_voce():
    """Voce gratuita Kokoro: due file, scaricati la prima volta e controllati."""
    VOCI.mkdir(exist_ok=True)
    for nome, impronta in FILE_VOCE.items():
        dest = VOCI / nome
        for tentativo in range(4):
            if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest() == impronta:
                break
            time.sleep(5 * tentativo)
            print("Scarico la voce:", nome)
            try:
                with requests.get(URL_VOCE + nome, timeout=120, stream=True) as d:
                    d.raise_for_status()
                    with open(dest, "wb") as fh:
                        for pezzo in d.iter_content(1 << 20):
                            fh.write(pezzo)
            except requests.RequestException as e:
                print("Download non riuscito:", type(e).__name__)
        else:
            sys.exit(f"Impossibile scaricare la voce ({nome})")


def frasi(testo):
    """Divide in frasi; quelle di una o due parole restano unite alla successiva, così suonano naturali."""
    out, attesa = [], ""
    for f in re.split(r"(?<=[.!?])\s+", testo.strip()):
        attesa = f"{attesa} {f}".strip()
        if len(attesa.split()) >= 3:
            out.append(attesa)
            attesa = ""
    if attesa:
        out = out[:-1] + [f"{out[-1]} {attesa}"] if out else [attesa]
    return out


def crea_voce(scene):
    import numpy as np
    from kokoro_onnx import Kokoro
    scarica_voce()
    voce = Kokoro(*(str(VOCI / nome) for nome in FILE_VOCE))
    for i, s in enumerate(scene):
        s["wav"] = OUT / f"voce{i}.wav"
        s["frasi"] = []  # (testo, inizio, fine) di ogni frase, misurati sull'audio
        suoni, t = [], 0.0
        for frase in frasi(s["testo"]):
            audio, hz = voce.create(frase, voice=CFG["voce"], speed=CFG["velocita_voce"], lang="en-us")
            forti = np.flatnonzero(np.abs(audio) > 0.012)
            if not len(forti):
                continue
            # via i silenzi in testa e in coda: il ritmo resta serrato
            audio = audio[max(0, forti[0] - int(hz * 0.01)):forti[-1] + int(hz * 0.05)]
            s["frasi"].append((frase, t, t + len(audio) / hz))
            suoni += [audio, np.zeros(int(hz * 0.11), dtype=audio.dtype)]
            t += len(audio) / hz + int(hz * 0.11) / hz
        if not suoni:
            sys.exit(f"La voce non ha prodotto audio per la scena {i + 1}")
        with wave.open(str(s["wav"]), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(hz)
            w.writeframes((np.clip(np.concatenate(suoni), -1, 1) * 32767).astype("<i2").tobytes())
        s["parlato"] = durata_wav(s["wav"])
        # durata arrotondata al fotogramma, così audio e video restano allineati
        s["durata"] = round((s["parlato"] + PAUSA) * FPS) / FPS


# ---------- 3. immagini ----------
def contiene(etichette, nome):
    """Vero se una delle etichette è proprio quel nome, al singolare o al plurale."""
    return bool({nome, nome + "s", nome + "es"} & etichette)


def cerca_clip(ricerca, animale, da_evitare, durata, usati):
    """Scarica un video gratuito da Pixabay; None se non disponibile."""
    key = os.environ.get("PIXABAY_API_KEY", "").strip()
    if not key:
        return None
    try:
        r = requests.get("https://pixabay.com/api/videos/", timeout=30,
                         params={"key": key, "q": ricerca[:100], "per_page": 30, "safesearch": "true", "video_type": "film"})
        r.raise_for_status()
        scelte = []
        for v in r.json()["hits"]:
            file = [f for f in v["videos"].values() if f.get("url") and 0 < f.get("height", 0) <= 2160]
            if v["id"] in usati or not file:
                continue
            # la versione più leggera che riempie lo schermo in altezza; se manca, la più grande
            grandi = [f for f in file if f["height"] >= 1080]
            f = min(grandi, key=lambda f: f["height"]) if grandi else max(file, key=lambda f: f["height"])
            # prima quelli che mostrano l'animale, poi i verticali, i più lunghi e i più definiti
            etichette = {e.strip() for e in v.get("tags", "").lower().split(",")}
            # "sea otter" vale anche come "otter"
            fuori_tema = bool(animale) and (not (contiene(etichette, animale) or contiene(etichette, animale.split()[-1])) or
                                            any(contiene(etichette, x) for x in da_evitare))
            scelte.append((fuori_tema, f["width"] > f["height"], v.get("duration", 0) < durata, -min(f["height"], H), v["id"], f["url"]))
        if not scelte:
            print(f"Nessun video trovato per '{ricerca}'")
            return None
        if min(scelte)[0]:
            print(f"Nessuna clip sicura per '{ricerca}'")
            return None
        *_, ident, link = min(scelte)
        print(f"Clip per '{ricerca}': {ident}")
        dest = OUT / f"clip{ident}.mp4"
        with requests.get(link, timeout=120, stream=True) as d:
            d.raise_for_status()
            with open(dest, "wb") as fh:
                for pezzo in d.iter_content(1 << 20):
                    fh.write(pezzo)
        usati[ident] = dest
        return dest
    except (requests.RequestException, KeyError, ValueError) as e:
        # niente dettagli dell'errore: l'indirizzo contiene la chiave
        stato = getattr(getattr(e, "response", None), "status_code", "")
        print(f"Pixabay non disponibile per '{ricerca}': {type(e).__name__} {stato}")
    return None


def stacco(s):
    """Istante, dentro la scena, in cui l'inquadratura si stringe di colpo; None se la scena è già corta."""
    if s["durata"] < 2.4:
        return None
    inizi = [da for _, da, _ in s["frasi"][1:] if 0.9 <= da <= s["durata"] - 0.9]
    return round((min(inizi, key=lambda x: abs(x - s["durata"] / 2)) if inizi else s["durata"] * 0.52) * FPS) / FPS


COLORI = [("0x1b1464", "0x9b2d86"), ("0x0b3d5c", "0x14967f"), ("0x5c1a1b", "0xd9722e"),
          ("0x14213d", "0x4361ee"), ("0x2d1b4e", "0xc2416b")]


def crea_scena(i, s, animale, da_evitare, usati):
    dest = OUT / f"scena{i}.mp4"
    clip = cerca_clip(s.get("ricerca", ""), animale, da_evitare, s["durata"], usati)
    if not clip and animale:
        clip = cerca_clip(animale, animale, da_evitare, s["durata"], usati)
    salto = 0.0
    if not clip and usati:  # meglio l'animale giusto già visto, da un altro punto, che uno sbagliato
        clip = list(usati.values())[i % len(usati)]
        lungo = float(esegui(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip]))
        salto = max(0.0, lungo - s["durata"]) * ((i * 0.37 + 0.45) % 1)
        print(f"Riuso {clip.name} dal secondo {salto:.1f}")
    if clip:
        ingresso = ["-stream_loop", "-1", "-ss", f"{salto:.2f}", "-i", clip]
        filtro = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},eq=saturation=1.15"
        # avvicinamento lento e, a metà, stacco più stretto
        k = round((stacco(s) or 99) * FPS)
        filtro += (f",fps={FPS},scale={W * 2}:{H * 2}:flags=bilinear,zoompan=z='if(lt(on,{k}),1.02+0.0007*on,1.24+0.0007*(on-{k}))'"
                   f":x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.45':d=1:s={W}x{H}:fps={FPS}")
    else:  # senza Pixabay: sfondo sfumato animato
        a, b = COLORI[i % len(COLORI)]
        ingresso = ["-f", "lavfi", "-i", f"gradients=s={W}x{H}:c0={a}:c1={b}:speed=0.02:r={FPS}:seed={i + 1}"]
        filtro = "null"
    esegui(["ffmpeg", "-y", *ingresso, "-i", s["wav"], "-t", f"{s['durata']:.4f}",
            "-map", "0:v:0", "-map", "1:a:0", "-vf", f"{filtro},fps={FPS},setsar=1,format=yuv420p",
            "-af", "aresample=44100,apad", "-ac", "2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-c:a", "pcm_s16le", dest.with_suffix(".mov")])
    return dest.with_suffix(".mov")


# ---------- 4. sottotitoli ----------
def tempo(t):
    c = round(t * 100)
    return f"{c // 360000}:{c // 6000 % 60:02d}:{c // 100 % 60:02d}.{c % 100:02d}"


def gruppi(parole, massimo=16):
    """Divide le parole in blocchi brevi, senza superare la punteggiatura."""
    blocco = []
    for p in parole:
        if blocco and len(" ".join(x[0] for x in blocco + [p])) > massimo:
            yield blocco
            blocco = []
        blocco.append(p)
        if re.search(r"[.!?,;:]$", p[0]):
            yield blocco
            blocco = []
    if blocco:
        yield blocco


GIALLO, ACCESO = "&H00E6FF&", "&HFFFFFF&"  # colori in formato BGR


def crea_sottotitoli(scene):
    righe = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Testo,Pixelify Sans,138,&H0000E6FF,&H00000000,&H00000000,-1,1,8,9,5,90,90,0

[Events]
Format: Layer, Start, End, Style, Text"""]
    inizio = 0.0
    for s in scene:
        blocchi = []
        for frase, da, a in s["frasi"]:
            testi = [re.sub(r"[{}\\\\]", "", p).lower() for p in frase.split()]
            # tempo di ogni parola: lunghezza, più una pausa dopo la punteggiatura
            pesi = [len(p) + 2 + (4 if re.search(r"[,;:]$", p) else 7 if re.search(r"[.!?]$", p) else 0) for p in testi]
            pesi[-1] = len(testi[-1]) + 2  # dopo l'ultima parola non c'è pausa
            t, parole = inizio + da, []
            for p, peso in zip(testi, pesi):
                parole.append((p, t))
                t += (a - da) * peso / sum(pesi)
            blocchi += gruppi(parole)
        for n, blocco in enumerate(blocchi):
            fine_blocco = blocchi[n + 1][0][1] if n + 1 < len(blocchi) else inizio + s["durata"]
            for i, (_, da) in enumerate(blocco):
                a = blocco[i + 1][1] if i + 1 < len(blocco) else fine_blocco
                testo = " ".join(f"{{\\1c{ACCESO if j == i else GIALLO}}}{p}" for j, (p, _) in enumerate(blocco))
                # ogni blocco entra con un piccolo rimbalzo
                pop = "\\fscx70\\fscy70\\t(0,80,\\fscx110\\fscy110)\\t(80,150,\\fscx100\\fscy100)" if i == 0 else ""
                righe.append(f"Dialogue: 0,{tempo(da)},{tempo(a)},Testo,{{\\pos({W // 2},560){pop}}}{testo}")
        inizio += s["durata"]
    (OUT / "sub.ass").write_text("\n".join(righe) + "\n", encoding="utf-8")


def stile():
    """Ogni tre video due sono disegnati e uno ha riprese vere (STILE nell'ambiente forza la scelta)."""
    scelto = os.environ.get("STILE", "").strip()
    if scelto in ("riprese", "disegni"):
        return scelto
    storico = json.loads(STORICO.read_text(encoding="utf-8"))
    ultimi = [s.get("stile", "riprese") for s in storico[-2:]]
    return "riprese" if ultimi == ["disegni", "disegni"] else "disegni"


def scene_disegnate(scene):
    import disegni
    file = disegni.disegna([s["disegno"] for s in scene], OUT)
    return [disegni.anima(f, d, s["wav"], OUT / f"scena{i}.mov", s["durata"], stacco(s), i, W, H, FPS)
            for i, (s, f, d) in enumerate(zip(scene, file, disegni.profondita(file)))]


def crea():
    OUT.mkdir(exist_ok=True)
    for f in OUT.iterdir():
        f.unlink()
    tipo = stile()
    print("Stile:", tipo)
    testo = os.environ.get("TESTO_PROVA")  # per provare senza Gemini: percorso di un JSON già pronto
    post = valida(json.loads(Path(testo).read_text(encoding="utf-8"))) if testo else scrivi_testo(tipo)
    scene = post["scene"]
    print("Argomento:", post["titolo"])
    crea_voce(scene)
    file = None
    if tipo == "disegni":
        try:
            file = scene_disegnate(scene)
        except Exception as e:  # meglio un video con riprese vere che nessun video
            print(f"Disegni non riusciti, passo alle riprese: {type(e).__name__} {str(e)[:200]}")
            tipo = "riprese"
    if not file:
        usati = {}  # clip già scaricate
        file = [crea_scena(i, s, post["animale"], post["da_evitare"], usati) for i, s in enumerate(scene)]
    totale, cambi = 0.0, []
    for s in scene:
        cambi.append(totale)
        totale += s["durata"]
    crea_musica(OUT / "musica.wav", totale, cambi[1:], seme=int(time.time()) // 86400)
    (OUT / "lista.txt").write_text("".join(f"file '{f.name}'\n" for f in file))
    crea_sottotitoli(scene)
    # prima la voce da sola: il livellamento del volume, fatto insieme al resto, mangiava gli ultimi secondi
    esegui(["ffmpeg", "-y", "-f", "concat", "-i", "lista.txt", "-vn", "-af", f"{SUONO},aresample=44100,apad", "-ac", "2",
            "-t", f"{totale:.3f}", "-c:a", "pcm_s16le", "voce.wav"], cwd=OUT)
    esegui(["ffmpeg", "-y", "-f", "concat", "-i", "lista.txt", "-i", "musica.wav", "-i", "voce.wav",
            "-filter_complex", f"[0:v]ass=sub.ass:fontsdir=../font[v];[2:a]asplit[voce][guida];[1:a]volume={CFG['volume_musica']},"
            "apad,aformat=channel_layouts=stereo[m];[m][guida]sidechaincompress=threshold=0.05:ratio=4:attack=15:release=250[sotto];"
            "[voce][sotto]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.84:level=0[a]",
            "-map", "[v]", "-map", "[a]", "-t", f"{totale:.3f}", "-ar", "44100", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "video.mp4"], cwd=OUT)
    tag = []
    for h in CFG["hashtag_fissi"] + post["hashtag"][:5]:
        h = "#" + re.sub(r"\W", "", h)
        if len(h) > 1 and h.lower() not in [x.lower() for x in tag]:
            tag.append(h)
    tag = tag[:5]  # TikTok ne accetta cinque
    didascalia = f"{post['descrizione']}\n\n{' '.join(tag)}"
    (OUT / "post.json").write_text(json.dumps({"titolo": post["titolo"], "didascalia": didascalia, "stile": tipo},
                                              ensure_ascii=False, indent=2), encoding="utf-8")
    # controllo finale: audio e immagini devono durare uguale
    durate = [float(x) for x in esegui(["ffprobe", "-v", "error", "-show_entries", "stream=duration", "-of", "csv=p=0", OUT / "video.mp4"]).split()]
    if len(durate) != 2 or abs(durate[0] - durate[1]) > 0.3 or abs(durate[0] - totale) > 0.5:
        sys.exit(f"Video difettoso, non lo pubblico: durate {durate}, attesa {totale:.1f}")
    print("Video pronto:", OUT / "video.mp4", f"({sum(s['durata'] for s in scene):.0f} s)")


# ---------- 5. pubblicazione ----------
def buffer(query, variabili=None):
    r = requests.post("https://api.buffer.com", timeout=60, json={"query": query, "variables": variabili or {}},
                      headers={"Authorization": f"Bearer {chiave('BUFFER_API_KEY')}"})
    try:
        d = r.json()
    except ValueError:
        sys.exit(f"Risposta inattesa da Buffer ({r.status_code}): {r.text[:500]}")
    if r.status_code >= 400 or d.get("errors"):
        sys.exit(f"Errore Buffer ({r.status_code}): {json.dumps(d, ensure_ascii=False)[:1000]}")
    return d["data"]


def canale_tiktok():
    for org in buffer("query { account { organizations { id } } }")["account"]["organizations"]:
        canali = buffer("query($i: ChannelsInput!) { channels(input: $i) { id name service } }",
                        {"i": {"organizationId": org["id"]}})["channels"]
        for c in canali:
            if c["service"].lower() == "tiktok":
                return c
    sys.exit("Nessun profilo TikTok collegato a Buffer.")


def pubblica():
    post = json.loads((OUT / "post.json").read_text(encoding="utf-8"))
    canale = canale_tiktok()
    # Buffer scarica il video da un indirizzo pubblico: usiamo una release del repository
    repo = chiave("GITHUB_REPOSITORY")
    tag = time.strftime("video-%Y%m%d-%H%M%S")
    esegui(["gh", "release", "create", tag, OUT / "video.mp4", "--repo", repo, "--title", post["titolo"], "--notes", ""])
    url = f"https://github.com/{repo}/releases/download/{tag}/video.mp4"
    if requests.head(url, allow_redirects=True, timeout=60).status_code != 200:
        sys.exit("Il video non è raggiungibile pubblicamente: il repository deve essere pubblico.")
    ris = buffer("""mutation($i: CreatePostInput!) { createPost(input: $i) {
        __typename ... on PostActionSuccess { post { id } } ... on MutationError { message } } }""",
                 {"i": {"channelId": canale["id"], "text": post["didascalia"], "schedulingType": "automatic",
                        "mode": "shareNow", "aiAssisted": True,
                        "metadata": {"tiktok": {"isAiGenerated": True}}, "assets": [{"video": {"url": url}}]}})["createPost"]
    if ris["__typename"] != "PostActionSuccess":
        sys.exit(f"Buffer ha rifiutato il post: {ris.get('message', ris)}")
    storico = json.loads(STORICO.read_text(encoding="utf-8"))
    storico.append({"data": time.strftime("%Y-%m-%d %H:%M"), "titolo": post["titolo"], "stile": post.get("stile", "riprese"), "video": url})
    STORICO.write_text(json.dumps(storico, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Inviato a Buffer per @{canale['name']}: {post['titolo']}")


def verifica():
    print("Tutto a posto. Profilo TikTok collegato:", canale_tiktok()["name"])


if __name__ == "__main__":
    comandi = {"crea": crea, "pubblica": pubblica, "verifica": verifica, "stile": lambda: print(stile())}
    if len(sys.argv) != 2 or sys.argv[1] not in comandi:
        sys.exit(__doc__)
    comandi[sys.argv[1]]()
