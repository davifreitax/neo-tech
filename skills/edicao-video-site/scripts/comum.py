"""O que os três passos usam: instalar o que falta, ouvir o vídeo e falar com o ffmpeg."""
import base64
import html
import importlib
import json
import mimetypes
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import urllib.request

AQUI = pathlib.Path(__file__).resolve().parent.parent
ATIVOS = AQUI / "assets"
MODELOS = pathlib.Path(os.environ.get("NEO_MODELOS", pathlib.Path.home() / "modelos-fala"))
FALA = "sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8"
FPS, W, H = 30, 1080, 1920


def precisa(modulo, pacote=None):
    try:
        return importlib.import_module(modulo)
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", pacote or modulo], check=True)
        importlib.invalidate_caches()
        return importlib.import_module(modulo)


def ff(*a, entrada=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], input=entrada, capture_output=True)
    if r.returncode:
        raise SystemExit("ffmpeg: " + r.stderr.decode(errors="replace")[-1500:])
    return r.stdout


def sonda(v):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(v)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"Não consegui abrir o vídeo: {r.stderr[-300:]}")
    j = json.loads(r.stdout)
    vs = [s for s in j["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
    if not vs:
        return {"w": W, "h": H, "dur": float(j["format"]["duration"]), "hdr": False, "som": True, "so_audio": True}
    s = vs[0]
    w, h = s["width"], s["height"]
    giro = next((abs(int(x.get("rotation", 0))) for x in s.get("side_data_list", []) if "rotation" in x), 0)
    if giro in (90, 270):
        w, h = h, w
    return {"w": w, "h": h, "dur": float(j["format"]["duration"]), "hdr": s.get("color_transfer") in ("arib-std-b67", "smpte2084"), "som": any(x["codec_type"] == "audio" for x in j["streams"])}


def som(v, taxa=16000):
    np = precisa("numpy")
    return np.frombuffer(ff("-i", v, "-vn", "-ac", 1, "-ar", taxa, "-f", "f32le", "-"), np.float32).copy()


def reconhecedor():
    so = precisa("sherpa_onnx", "sherpa-onnx")
    d = next((p for p in (MODELOS / FALA, pathlib.Path("/home/claude/modelos") / FALA) if (p / "tokens.txt").exists()), None)
    if not d:
        MODELOS.mkdir(parents=True, exist_ok=True)
        print("Baixando o reconhecedor de fala (cerca de 480 MB, uma vez por sessão)...", flush=True)
        with urllib.request.urlopen(f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{FALA}.tar.bz2") as r, tarfile.open(fileobj=r, mode="r|bz2") as t:
            t.extractall(MODELOS, filter="data")
        d = MODELOS / FALA
    n = lambda x: str(d / x)
    return so.OfflineRecognizer.from_transducer(encoder=n("encoder.int8.onnx"), decoder=n("decoder.int8.onnx"), joiner=n("joiner.int8.onnx"), tokens=n("tokens.txt"), model_type="nemo_transducer", num_threads=os.cpu_count() or 2)


def volume(x, taxa=16000):
    """Volume a cada 10 ms e o limite que separa fala de silêncio."""
    np = precisa("numpy")
    p = taxa // 100
    q = x[: len(x) // p * p].reshape(-1, p)
    e = np.sqrt((q ** 2).mean(1) + 1e-12)
    chao, alto = np.percentile(e, 8), np.percentile(e, 92)
    return e, max(chao * 2.2, alto * .045, 1e-4)


def ouve(x, rec=None):
    """Palavras com início e fim, em segundos. Divide o áudio nas pausas para não perder nada em vídeo longo."""
    np = precisa("numpy")
    rec = rec or reconhecedor()
    e, lim = volume(x)
    cortes, ini, n = [], 0, len(e)
    while ini < n:
        fim = min(n, ini + 2400)
        if fim < n:  # procura a pausa mais silenciosa entre 14 e 24 s
            j = np.convolve(e[ini + 1400:fim], np.ones(25) / 25, "same")
            fim = ini + 1400 + int(j.argmin())
        cortes.append((ini, fim))
        ini = fim
    ps = []
    for a, b in cortes:
        pedaco = np.concatenate([np.zeros(3200, np.float32), x[a * 160:b * 160], np.zeros(6400, np.float32)])
        pico = np.abs(pedaco).max()
        if pico < 1e-4:
            continue
        q = rec.create_stream()
        q.accept_waveform(16000, pedaco * min(12, .7 / pico))
        rec.decode_stream(q)
        for t, s in zip(q.result.tokens, q.result.timestamps):
            s = a / 100 + s - .2
            if t.startswith((" ", "▁")) or not ps:
                ps.append({"p": t.strip(" ▁"), "a": s, "b": s + .12})
            else:
                ps[-1]["p"] += t
                if not re.fullmatch(r"\W+", t):
                    ps[-1]["b"] = s + .12
    ps = [p for p in ps if re.search(r"\w", p["p"])]
    for k, p in enumerate(ps):  # ajusta pontas pelo volume: o reconhecedor marca o meio do som
        lim_a = ps[k - 1]["b"] if k else 0
        lim_b = ps[k + 1]["a"] - .02 if k + 1 < len(ps) else len(e) / 100
        i = int(max(0, p["a"]) * 100)
        while i > max(lim_a, p["a"] - .45) * 100 and e[max(0, i - 6):i + 1].max() > lim:
            i -= 1
        j = min(len(e) - 1, int(p["b"] * 100))
        while j < min(lim_b, p["b"] + .7) * 100 and e[j:j + 7].max() > lim:
            j += 1
        p["a"], p["b"] = round(max(lim_a, min(p["a"], i / 100)), 2), round(max(p["a"] + .05, min(lim_b, max(p["b"], j / 100))), 2)
    return ps


def dado(p):
    p = pathlib.Path(p)
    return f"data:{mimetypes.guess_type(p.name)[0] or 'font/woff2'};base64," + base64.b64encode(p.read_bytes()).decode()


def tx(s):
    s = html.escape(str(s or "")).replace("\n", "<br>")
    return re.sub(r"\*(.+?)\*", r'<span class="traco">\1</span>', s)


def navegador(p):
    op = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]  # 3D sem placa de vídeo
    try:
        return p.chromium.launch(args=op)
    except Exception:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        return p.chromium.launch(args=op)


def limpa(d):
    shutil.rmtree(d, ignore_errors=True)
    pathlib.Path(d).mkdir(parents=True)
