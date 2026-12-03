"""Whisper en la tarjeta de video (NVIDIA) cuando se puede; si no, en el procesador.

Uso: from whisper_gpu import modelo; model = modelo()            (large-v3-turbo)
     modelo("large-v3"), modelo(cpu=True) o la variable WHISPER_CPU=1 para forzar el procesador.

12-11-2026: IMG_6339 (15:51) tardaba ~1 hora en el procesador (ocupado con otros renders) y 2,4 min en la RTX 3050.
Para la GPU hacen falta cuBLAS y cuDNN de CUDA 12: `python -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"`.
En Windows esas DLL quedan en site-packages\\nvidia\\*\\bin y nadie las busca ahí: se agregan aquí antes de cargar.
La falta de una DLL solo aparece al transcribir (no al cargar el modelo), por eso se prueba con 1 s de silencio.
"""
import glob, os, site

import numpy as np


def _dlls():
    raices = site.getsitepackages() + [site.getusersitepackages()]
    for raiz in raices:
        for d in glob.glob(os.path.join(raiz, "nvidia", "*", "bin")) + glob.glob(os.path.join(raiz, "Lib", "site-packages", "nvidia", "*", "bin")):
            try:
                os.add_dll_directory(d)
            except (OSError, AttributeError):
                pass
            os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")


def modelo(nombre="large-v3-turbo", cpu=False):
    from faster_whisper import WhisperModel
    if not cpu and os.environ.get("WHISPER_CPU") != "1":
        try:
            _dlls()
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                m = WhisperModel(nombre, device="cuda", compute_type="float16")
                segs, _ = m.transcribe(np.zeros(16000, np.float32), language="es")
                list(segs)
                print("Whisper en la GPU", flush=True)
                return m
        except Exception as e:
            print(f"GPU no disponible ({str(e).splitlines()[0][:120]}): uso el procesador", flush=True)
    return WhisperModel(nombre, device="cpu", compute_type="int8")
