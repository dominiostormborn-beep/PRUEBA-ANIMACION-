"""
Transcripción (faster-whisper) con tiempos por palabra y agrupación en bloques cortos.

  python3 subtitles.py audio.mp3            -> audio.words.json  (+ imprime el texto con tiempos)
  python3 subtitles.py audio.mp3 --lang es
"""
import json
import os
import re
import sys

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")


def transcribe(audio, lang=None, model="small", cache=True):
    out = os.path.splitext(audio)[0] + ".words.json"
    if cache and os.path.exists(out):
        return json.load(open(out))
    from faster_whisper import WhisperModel
    import subprocess
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, dtype=np.float32)
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segs, info = m.transcribe(pcm, language=lang, word_timestamps=True, vad_filter=False,
                              beam_size=5, condition_on_previous_text=True)
    words = []
    for s in segs:
        for w in s.words:
            words.append({"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)})
    data = {"language": info.language, "words": words}
    json.dump(data, open(out, "w"), ensure_ascii=False, indent=1)
    return data


def chunks(words, max_words=3, max_chars=18, max_gap=0.35):
    """Agrupa palabras en bloques cortos; corta en puntuación o pausas."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        text = " ".join(x["w"] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = (len(cur) >= max_words or len(text) >= max_chars or re.search(r"[.,!?;:…]$", w["w"])
               or nxt is None or nxt["start"] - w["end"] > max_gap
               or nxt["start"] - w["start"] > 0.85          # whisper estira el final de la palabra en pausas
               or (nxt and len(text) + 1 + len(nxt["w"]) > max_chars + 4))
        if brk:
            out.append({"text": text, "start": cur[0]["start"], "end": cur[-1]["end"], "words": list(cur)})
            cur = []
    # extender cada bloque hasta el siguiente si el hueco es chico (evita parpadeo)
    for a, b in zip(out, out[1:]):
        if b["start"] - a["end"] < 0.4:
            a["end"] = b["start"]
    return out


def find(words, phrase, after=0.0):
    """Tiempo de inicio de una frase en la transcripción (búsqueda difusa por palabras)."""
    norm = lambda s: re.sub(r"[^\wáéíóúñü]", "", s.lower())
    target = [norm(x) for x in phrase.split() if norm(x)]
    ws = [norm(w["w"]) for w in words]
    for i in range(len(ws)):
        if words[i]["start"] < after:
            continue
        if ws[i: i + len(target)] == target:
            return words[i]["start"]
    # coincidencia parcial: primera palabra
    for i in range(len(ws)):
        if words[i]["start"] >= after and target and ws[i].startswith(target[0][:5]):
            return words[i]["start"]
    raise KeyError(f"frase no encontrada: {phrase!r}")


if __name__ == "__main__":
    a = sys.argv[1]
    lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else None
    d = transcribe(a, lang, cache=False)
    print("idioma:", d["language"])
    for c in chunks(d["words"]):
        print(f"{c['start']:7.2f}-{c['end']:6.2f}  {c['text']}")
