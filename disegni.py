"""Disegni realistici fatti sul momento, senza chiavi né abbonamenti (modello libero Sana Sprint),
e animati in profondità: il soggetto si muove rispetto allo sfondo."""
import gc, os, subprocess, time

import numpy as np

MODELLO = ("Efficient-Large-Model/Sana_Sprint_0.6B_1024px_diffusers", "aa76e7f4f4928f378716b6716a2130fba3caf5b1")
PROFONDITA = ("onnx-community/depth-anything-v2-small", "4472b7362082ad9968fee890ca0f1e5aca36b93d")
STILE = ", highly detailed realistic digital painting, wildlife illustration, dramatic cinematic lighting, rich colors, sharp focus"
LARGO, ALTO = 768, 1344


def disegna(descrizioni, cartella):
    """Un disegno verticale per ogni descrizione; restituisce i percorsi."""
    import torch
    from diffusers import SanaSprintPipeline
    torch.set_num_threads(os.cpu_count() or 4)
    base = os.environ.get("CARTELLA_DISEGNI") or MODELLO[0]
    extra = {} if os.path.isdir(base) else {"revision": MODELLO[1]}
    p = SanaSprintPipeline.from_pretrained(base, torch_dtype={"default": torch.float32, "text_encoder": torch.bfloat16}, **extra)
    p.set_progress_bar_config(disable=True)
    with torch.no_grad():
        testi = [p.encode_prompt(d.rstrip(". ") + STILE, device="cpu", max_sequence_length=300)[:2] for d in descrizioni]
    p.text_encoder = None  # libera memoria prima di disegnare
    gc.collect()
    file = []
    for i, (e, m) in enumerate(testi):
        t = time.time()
        im = p(prompt=None, prompt_embeds=e.float(), prompt_attention_mask=m, num_inference_steps=2, width=LARGO, height=ALTO,
               use_resolution_binning=False, generator=torch.Generator().manual_seed(int(time.time()) + i)).images[0]
        if np.asarray(im).std() < 8:
            raise RuntimeError("disegno vuoto")
        file.append(cartella / f"disegno{i}.png")
        im.save(file[-1])
        print(f"Disegno {i + 1} di {len(testi)}: {time.time() - t:.0f} s", flush=True)
    del p
    gc.collect()
    return file


def profondita(file):
    """Per ogni disegno, quanto è vicino ogni punto (0 lontano, 1 vicino)."""
    import cv2, onnxruntime
    from huggingface_hub import hf_hub_download
    rete = onnxruntime.InferenceSession(hf_hub_download(PROFONDITA[0], "onnx/model.onnx", revision=PROFONDITA[1]), providers=["CPUExecutionProvider"])
    out = []
    for f in file:
        x = cv2.resize(cv2.imread(str(f))[..., ::-1], (392, 686), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
        d = rete.run(None, {rete.get_inputs()[0].name: x})[0].squeeze()
        a, b = np.percentile(d, [2, 98])
        d = np.clip((d - a) / max(b - a, 1e-6), 0, 1).astype(np.float32)
        # allarga un poco il soggetto e ammorbidisce, così i contorni non si strappano
        out.append(cv2.GaussianBlur(cv2.dilate(d, np.ones((9, 9))), (0, 0), 7))
    return out


def anima(file, d, wav, dest, durata, stacco, n, W, H, FPS):
    """Movimento di camera con parallasse; dopo 'stacco' secondi l'inquadratura si stringe di colpo."""
    import cv2
    im = cv2.resize(cv2.imread(str(file)), (W, H), interpolation=cv2.INTER_LANCZOS4)
    im = np.clip(im + 0.5 * (im.astype(np.float32) - cv2.GaussianBlur(im, (0, 0), 2)), 0, 255).astype(np.uint8)
    d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
    # punto da stringere: il centro della parte più vicina, senza andare troppo ai bordi
    peso = np.clip(d - 0.6, 0, 1) + 1e-6
    fx = float(np.clip((peso.sum(0) * np.arange(W)).sum() / peso.sum(), W * 0.35, W * 0.65))
    fy = float(np.clip((peso.sum(1) * np.arange(H)).sum() / peso.sum(), H * 0.35, H * 0.6))
    X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    quanti = round(durata * FPS)
    verso = [(1, 0.25), (-1, 0.2), (0.35, -1), (-0.6, 0.8)][n % 4]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(wav),
                           "-map", "0:v:0", "-map", "1:a:0", "-t", f"{durata:.4f}", "-vf", "setsar=1,format=yuv420p", "-af", "aresample=44100,apad", "-ac", "2",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "pcm_s16le", str(dest)], stdin=subprocess.PIPE)
    for k in range(quanti):
        t = k / FPS
        dopo = stacco is not None and t >= stacco
        u = (t - stacco) / max(durata - stacco, 0.1) if dopo else t / (stacco or durata)
        zoom = (1.30 if dopo else 1.07) + 0.09 * u + (0.10 * np.exp(-t * 14) if not dopo else 0.08 * np.exp(-(t - stacco) * 14))
        passo = (u - 0.5) * 2 * (-1 if dopo else 1)
        sx, sy = verso[0] * passo * 26, verso[1] * passo * 18
        mx = (X - W / 2) / zoom + (fx if dopo else W / 2)
        my = (Y - H / 2) / zoom + (fy if dopo else H / 2)
        mx += np.clip(W / 2 / zoom - (fx if dopo else W / 2), 0, None) - np.clip((fx if dopo else W / 2) + W / 2 / zoom - W, 0, None)
        my += np.clip(H / 2 / zoom - (fy if dopo else H / 2), 0, None) - np.clip((fy if dopo else H / 2) + H / 2 / zoom - H, 0, None)
        mx, my = mx.astype(np.float32), my.astype(np.float32)
        vicino = cv2.remap(d, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - 0.5
        q = cv2.remap(im, (mx - sx * vicino).astype(np.float32), (my - sy * vicino).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        ff.stdin.write(q.tobytes())
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("montaggio del disegno non riuscito")
    return dest
