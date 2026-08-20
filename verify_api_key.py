"""
Verifica si una API key es valida y a que servicio pertenece.

Uso:
    python verify_api_key.py <API_KEY>
    # o via variable de entorno:
    API_KEY=sk_xxx python verify_api_key.py

Prueba la key contra ElevenLabs, OpenAI y Google Gemini y reporta
cual servicio la acepta. La key nunca debe escribirse en este archivo
ni commitearse al repositorio.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request

TIMEOUT = 15


def detectar_formato(key):
    """Indica a que servicio parece pertenecer la key segun su formato."""
    if re.fullmatch(r"sk_[0-9a-f]{48}", key):
        return "ElevenLabs (sk_ + 48 hex)"
    if key.startswith("sk-"):
        return "OpenAI (sk- con guion)"
    if key.startswith("AIza"):
        return "Google Gemini (AIza...)"
    return "desconocido"


def _peticion(url, headers=None):
    """Hace un GET y devuelve (status_code, cuerpo) o (None, error)."""
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


def probar_elevenlabs(key):
    return _peticion("https://api.elevenlabs.io/v1/user", {"xi-api-key": key})


def probar_openai(key):
    return _peticion("https://api.openai.com/v1/models",
                     {"Authorization": f"Bearer {key}"})


def probar_gemini(key):
    return _peticion(
        "https://generativelanguage.googleapis.com/v1beta/models?key=" + key)


def main():
    key = sys.argv[1] if len(sys.argv) > 1 else os.getenv("API_KEY")
    if not key:
        print("Error: entrega la key como argumento o en la variable API_KEY")
        sys.exit(1)

    print(f"Formato detectado: {detectar_formato(key)}\n")

    servicios = [
        ("ElevenLabs", probar_elevenlabs),
        ("OpenAI", probar_openai),
        ("Google Gemini", probar_gemini),
    ]

    valida_en = []
    for nombre, prueba in servicios:
        status, cuerpo = prueba(key)
        if status is None:
            print(f"[{nombre}] sin conexion ({cuerpo})")
        elif status == 200:
            print(f"[{nombre}] VALIDA (HTTP 200)")
            valida_en.append(nombre)
            if nombre == "ElevenLabs":
                try:
                    datos = json.loads(cuerpo)
                    sub = datos.get("subscription", {})
                    print(f"    plan: {sub.get('tier', '?')}, "
                          f"caracteres usados: {sub.get('character_count', '?')}"
                          f"/{sub.get('character_limit', '?')}")
                except (json.JSONDecodeError, AttributeError):
                    pass
        else:
            print(f"[{nombre}] rechazada (HTTP {status})")

    print()
    if valida_en:
        print(f"Resultado: la key es valida en {', '.join(valida_en)}")
    else:
        print("Resultado: ningun servicio acepto la key "
              "(invalida, revocada o sin conexion a los servicios)")


if __name__ == "__main__":
    main()
