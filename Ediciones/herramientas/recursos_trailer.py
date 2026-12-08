"""Recursos visuales de trailer (guía: references/trailers.md de la skill). Se aplican cuadro a cuadro (numpy RGB).
"efectos": [{"tipo": ..., "t": s, ...}]
  parpadeo   t, pulsos 3, luz 0.06     la toma se va a casi negro 3 cuadros y vuelve 3: empuja a la sección siguiente. Máximo 3 pulsos
  pestaneo   t                         un solo negro de 4 cuadros dentro de la misma toma
  quemado    t, dur 0.33               blanco -> naranja -> imagen, en la caída de la música
  byn | negativo | posterizado | contornos   t, dur 0.10    cambio de tratamiento sobre la MISMA toma, uno por golpe
  radial     t, dur 0.20, fuerza 0.10  desenfoque radial con los colores separados (corte rápido)
"tarjetas": [{"a": s, "b": s, "chica": "VIENES A", "grande": "RECORDAR", "fondo": "negro" | "imagen", "barrido": 0.7, "y": 0.5}]
  línea chica espaciada + línea gruesa; una luz pasa de izquierda a derecha y va encendiendo las letras. y = altura (0 arriba, 1 abajo)
Uso en código:  r = Recursos(spec, ancho, alto, fps);  cuadro = r(cuadro, t)
Uso suelto:     python recursos_trailer.py <video> <spec.json> <salida.mp4> [inicio dur]"""
import json, os, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
_E = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHICA = os.path.join(_E, "estilo", "fuentes", "Montserrat-Medium.ttf")
GRANDE = os.path.join(_E, "estilo", "fuentes", "Anton-Regular.ttf")
DUR = {"pestaneo": 4 / 30, "quemado": 0.33, "radial": 0.20}


class Recursos:
    def __init__(self, spec, w, h, fps=30):
        self.w, self.h, self.fps = w, h, fps
        self.ef = [dict(e) for e in spec.get("efectos", [])]
        for e in self.ef:
            if e["tipo"] == "parpadeo":
                e["pulsos"] = min(3, e.get("pulsos", 3)); e["dur"] = e["pulsos"] * 6 / 30
            e.setdefault("dur", DUR.get(e["tipo"], 0.10))
        # más de 3 destellos en un segundo puede provocar crisis en personas fotosensibles (límite de WCAG 2.3.1)
        d = sorted(x for e in self.ef for x in ([e["t"] + k * 0.2 for k in range(e["pulsos"])] if e["tipo"] == "parpadeo" else [e["t"]] if e["tipo"] in ("pestaneo", "quemado", "negativo") else []))
        for x in d:
            if sum(1 for y in d if x <= y < x + 1) > 3:
                print(f"AVISO: más de 3 destellos en el segundo que empieza en {x:.2f}"); break
        self.tj = [dict(c, m=self._mascara(c)) for c in spec.get("tarjetas", [])]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        self.mancha = np.clip(1.25 - np.hypot((xx / w - 0.78), (yy / h - 0.42) * h / max(w, h)) * 1.3, 0, 1)[..., None]

    def _linea(self, txt, ruta, size, esp, maxw):
        while True:
            f = ImageFont.truetype(ruta, size); an = sum(f.getlength(c) for c in txt) + esp * size * (len(txt) - 1)
            if an <= maxw or size < 12: return f, an, size
            size = int(size * 0.95)

    def _mascara(self, c):
        im = Image.new("L", (self.w, self.h), 0); dr = ImageDraw.Draw(im); base = min(self.w, self.h); cy = self.h * c.get("y", 0.5); mw = self.w * 0.84
        g = c.get("grande", ""); s = c.get("chica", "")
        fg, ag, sg = self._linea(g or " ", GRANDE, int(base * 0.17), 0.02, mw); fs, as_, ss = self._linea(s or " ", CHICA, int(base * (0.05 if self.h > self.w else 0.036)), 0.42, mw)
        for txt, f, an, sz, esp, y in ((s, fs, as_, ss, 0.42, cy - (sg * 0.62 + ss if g else 0)), (g, fg, ag, sg, 0.02, cy)):
            x = (self.w - an) / 2
            for ch in txt: dr.text((x, y), ch, font=f, fill=255, anchor="lm"); x += f.getlength(ch) + esp * sz
        return (np.asarray(im).astype(np.float32) / 255)[..., None]

    def _efecto(self, f, e, u, k):
        T = e["tipo"]
        if T == "parpadeo": return f * e.get("luz", 0.06) if int(k * 30 / self.fps + 1e-6) % 6 < 3 else f
        if T == "pestaneo": return f * 0
        if T == "quemado":
            a = (1 - u) ** 1.5; col = np.array([255, 255, 255], np.float32) * max(0, 1 - u * 3) + np.array([255, 120, 25], np.float32) * min(1, u * 3)
            m = np.clip(a * 1.5 * (self.mancha + max(0, 1 - u * 3)), 0, 1); return f + (col - f * 0.35) * m
        if T == "byn": return np.clip((f @ np.array([.3, .59, .11], np.float32) - 110) * 1.7 + 110, 0, 255)[..., None].repeat(3, 2)
        if T == "negativo": return 255 - f
        if T == "posterizado": return np.floor(f / 64) * 85
        if T == "contornos":
            g = cv2.GaussianBlur(f.mean(2), (0, 0), 1.6); b = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)); return np.clip(b * 3, 0, 255)[..., None].repeat(3, 2)
        if T == "radial":
            F = e.get("fuerza", 0.10) * (1 - u); q = cv2.resize(f, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA); h, w = q.shape[:2]; ac = np.zeros_like(q)
            for i in range(12):
                for ch, ex in enumerate((1.0, 0.75, 0.5)):
                    z = 1 + F * ex * i / 11; M = np.float32([[z, 0, w / 2 * (1 - z)], [0, z, h / 2 * (1 - z)]]); ac[..., ch] += cv2.warpAffine(q[..., ch], M, (w, h), borderMode=cv2.BORDER_REPLICATE) / 12
            return cv2.resize(ac, (f.shape[1], f.shape[0]))
        return f

    def __call__(self, cuadro, t):
        act = [e for e in self.ef if e["t"] - 1e-3 <= t < e["t"] + e["dur"] - 1e-3]; tar = [c for c in self.tj if c["a"] - 1e-3 <= t < c["b"] - 1e-3]
        if not act and not tar: return cuadro
        f = cuadro.astype(np.float32)
        for e in act: f = self._efecto(f, e, (t - e["t"]) / e["dur"], round((t - e["t"]) * self.fps))
        for c in tar:
            if c.get("fondo", "negro") == "negro": f = f * 0
            d = c.get("barrido", 0.7); p = (t - c["a"]) / d; x = np.arange(self.w, dtype=np.float32)[None, :, None] / self.w; pos = -0.1 + 1.3 * p
            on = np.clip((pos - x) / 0.12, 0, 1); luz = np.exp(-((x - pos) / 0.05) ** 2) if p < 1.1 else 0
            sal = min(1, (c["b"] - t) / 0.15); al = c["m"] * np.clip(0.06 + 0.88 * on + luz, 0, 1) * sal
            f = f * (1 - al) + 255 * al
            if p < 1.1: f = f + 60 * cv2.GaussianBlur(c["m"] * np.float32(luz), (0, 0), 14)[..., None]
        return np.clip(f, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    v, sp, out = sys.argv[1:4]; ini, du = (sys.argv[4:6] if len(sys.argv) > 5 else ("0", None))
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", v], capture_output=True, text=True).stdout)["streams"][0]
    W, H = s["width"], s["height"]; a, b = map(int, s["r_frame_rate"].split("/")); fps = a / b; cor = ["-ss", ini] + (["-t", du] if du else [])
    r = Recursos(json.load(open(sp, encoding="utf-8")), W, H, fps)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin"] + cor + ["-i", v, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", s["r_frame_rate"], "-i", "-"] + cor + ["-i", v, "-map", "0:v", "-map", "1:a?", "-shortest",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-crf", "17", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    n = 0
    while len(q := dec.stdout.read(W * H * 3)) == W * H * 3:
        enc.stdin.write(r(np.frombuffer(q, np.uint8).reshape(H, W, 3), n / fps).tobytes()); n += 1
    enc.stdin.close(); sys.exit(enc.wait() or dec.wait() or print(f"{out}: {n} cuadros"))
