"""Piloto local para el Interludio III de La Era olvidada. Sin red por defecto."""
import argparse
import http.client
import json
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
HOST = "api.elevenlabs.io"
GUION = "guion_interludio_3.json"
CARPETA = "audios/cap1/campaign/era"


def cargar(nombre):
    return json.loads((BASE / nombre).read_text(encoding="utf-8-sig"))


def palabras(texto):
    return re.findall(r"\w+", texto.casefold())


def validar(condicion, motivo):
    if not condicion:
        raise ValueError(motivo)


def preparar(guion, voces, config):
    validar(guion["campaignId"] == "la_era_olvidada" and len(guion["items"]) == 9,
            "Se esperan únicamente las nueve entradas del Interludio III.")
    validar(config["model_id"] == "eleven_v4" and config["language"] == "auto"
            and config["output_format"] == "mp3_44100_128", "Configuración fuera del piloto.")
    for clave in ["stability", "similarity"]:
        validar(type(config[clave]) in (int, float) and 0 <= config[clave] <= 1, clave)
    validar(type(config["usePauseTag"]) is bool, "usePauseTag debe ser booleano.")
    plan = []
    for n, item in enumerate(guion["items"], 1):
        ident = f"cap1_era_interludio_3_{n}"
        validar(item["id"] == ident and item["output"] == f"{CARPETA}/interludio_3_{n}.mp3",
                f"ID o ruta inesperada en la entrada {n}.")
        segmentos = item["segments"]
        reparto = ["narrador"] if n < 9 else ["narrador", "ichtaca"] * 4 + ["narrador"]
        validar([s["speaker"] for s in segmentos] == reparto, f"Reparto incorrecto en {ident}")
        texto = " ".join(s["text"] for s in segmentos)
        validar(palabras(texto) == palabras(item["sourceText"]),
                f"Han cambiado las palabras o el orden de lectura en {ident}.")
        entradas = []
        for j, seg in enumerate(segmentos, 1):
            quien = seg["speaker"]
            voz = voces.get(quien, {}).get("voice_id", "")
            validar(re.fullmatch(r"[a-zA-Z0-9]{20}", voz), f"Falta una voz válida para {quien}.")
            t = seg["text"].strip()
            validar(seg["id"] == j and t and not re.search(r"[\[\]<>]", t),
                    f"Segmento inválido en {ident}, posición {j}.")
            if seg.get("pauseAfter") and config["usePauseTag"]:
                t += " [pause]"
            entradas.append({"voice_id": voz, "text": t})
        cuerpo = {"model_id": config["model_id"]}
        # Al no enviar language_code, ElevenLabs detecta el idioma.
        if len(entradas) == 1:
            ruta = "/v1/text-to-speech/" + entradas[0]["voice_id"]
            cuerpo.update(text=entradas[0]["text"], voice_settings={
                "stability": config["stability"], "similarity_boost": config["similarity"]})
        else:
            ruta = "/v1/text-to-dialogue"
            cuerpo.update(inputs=entradas, settings={
                "stability": config["stability"], "similarity": config["similarity"]})
        caracteres = sum(len(e["text"]) for e in entradas)
        validar(caracteres <= 2000, f"Entrada demasiado larga en {ident}.")
        plan.append(dict(numero=n, id=ident, label=item["label"], output=item["output"],
                         caracteres=caracteres, metodo="POST",
                         ruta=ruta + "?output_format=" + config["output_format"], body=cuerpo))
    return plan


def solicitar(tarea, clave):
    # Solo se utiliza tras la selección explícita de entradas y la autorización de gasto.
    conexion = http.client.HTTPSConnection(HOST, timeout=180)
    try:
        conexion.request("POST", tarea["ruta"],
                         body=json.dumps(tarea["body"], ensure_ascii=False).encode("utf-8"),
                         headers={"xi-api-key": clave, "Content-Type": "application/json",
                                  "Accept": "audio/mpeg"})
        respuesta = conexion.getresponse()
        if respuesta.status != 200:
            raise RuntimeError(f"ElevenLabs devolvió HTTP {respuesta.status}. Sin reintento.")
        tipo = respuesta.getheader("Content-Type", "").split(";")[0].strip().lower()
        validar(tipo in ("audio/mpeg", "audio/mp3", "application/octet-stream"),
                f"Tipo de respuesta inesperado {tipo}.")
        return respuesta.read()
    finally:
        conexion.close()


def generar(plan, destino, clave):
    validar(clave.strip(), "Falta ELEVENLABS_API_KEY en el entorno local.")
    for tarea in plan:
        mp3 = destino / tarea["output"]
        aviso = mp3.with_suffix(".pendiente.json")
        if mp3.exists() or aviso.exists():
            print(f"Omitida {tarea['numero']}. Ya existe el MP3 o una solicitud pendiente.")
            continue
        mp3.parent.mkdir(parents=True, exist_ok=True)
        # Reserva exclusiva antes de enviar. Si se pierde la respuesta, no repetir el gasto.
        with aviso.open("x", encoding="utf-8") as f:
            json.dump(tarea, f, ensure_ascii=False, indent=2)
        audio = solicitar(tarea, clave)
        validar(len(audio) > 1024 and (audio.startswith(b"ID3") or
                (audio[0] == 255 and audio[1] & 224 == 224)), "No se reconoce la respuesta MP3.")
        with mp3.open("xb") as f:
            f.write(audio)
        aviso.rename(mp3.with_suffix(".solicitud.json"))
        print(f"Guardado {mp3}")


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    seleccion = cli.add_mutually_exclusive_group()
    seleccion.add_argument("--entrada", type=int, choices=range(1, 10))
    seleccion.add_argument("--todas", action="store_true")
    cli.add_argument("--exportar-plan", action="store_true", help="Escribe el JSON local de solicitudes")
    cli.add_argument("--generar", action="store_true", help="Habilita la síntesis de pago")
    cli.add_argument("--autorizar-creditos", action="store_true")
    args = cli.parse_args(argv)
    if args.generar != args.autorizar_creditos or (args.generar and
            (args.exportar_plan or not (args.entrada or args.todas))):
        cli.error("La síntesis requiere --generar --autorizar-creditos y --entrada N o --todas.")
    plan = preparar(cargar(GUION), cargar("voces.json"), cargar("config.json"))
    if args.entrada:
        plan = [plan[args.entrada - 1]]
    for t in plan:
        print(f"{t['numero']}. {t['label']} — {t['caracteres']} caracteres")
    print(f"{len(plan)} solicitudes previstas, {sum(t['caracteres'] for t in plan)} caracteres.")
    if args.generar:
        generar(plan, BASE / "salida", os.environ.get("ELEVENLABS_API_KEY", ""))
    else:
        if args.exportar_plan:
            nombre = f"plan_{args.entrada}.json" if args.entrada else "plan.json"
            (BASE / nombre).write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")
        print("Simulación local. Ninguna petición a ElevenLabs.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, RuntimeError, http.client.HTTPException) as exc:
        sys.exit(f"Proceso detenido. {exc}")
