import whisper
import os
import google.generativeai as genai
from fpdf import FPDF
from pydub import AudioSegment

def transcribir_audio(audio_path):
    """
    Transcribe un archivo de audio utilizando Whisper.
    Primero convierte el archivo a .wav si no está en ese formato.
    """
    try:
        # Convertir a .wav si es necesario
        if not audio_path.endswith(".wav"):
            audio_path = convertir_a_wav(audio_path)

        # Verificar si la conversión fue exitosa
        if not audio_path or not os.path.exists(audio_path):
            print(f"Error: El archivo no se pudo convertir o no existe: {audio_path}")
            return None

        print(f"Procesando archivo en ruta absoluta: {audio_path}")
        model = whisper.load_model("base")
        result = model.transcribe(audio_path, fp16=False)
        return result["text"]
    except Exception as e:
        print(f"Error durante la transcripción: {e}")
        return None

def procesar_con_gemini(texto):
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

    generation_config = {
        "temperature": 1,
        "top_p": 0.95,
        "top_k": 40,
        "max_output_tokens": 8192,
        "response_mime_type": "text/plain",
    }

    model = genai.GenerativeModel(
        model_name="gemini-1.5-pro",
        generation_config=generation_config,
        system_instruction="Eres un experto en la materia. Genera una ficha médica profesional.",
    )

    chat_session = model.start_chat()
    response = chat_session.send_message(content=texto)

    return response.text

def generar_pdf(contenido, archivo_pdf):
    import os

    # Crear el directorio si no existe
    directorio = os.path.dirname(archivo_pdf)
    if not os.path.exists(directorio):
        os.makedirs(directorio)

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for linea in contenido.split("\n"):
        pdf.multi_cell(0, 10, linea)

    pdf.output(archivo_pdf)
    return archivo_pdf

def convertir_a_wav(input_path):
    """
    Convierte un archivo de audio a formato .wav.
    
    :param input_path: Ruta del archivo de entrada.
    :return: Ruta del archivo convertido en formato .wav.
    """
    try:
        # Ruta del archivo de salida
        output_path = os.path.splitext(input_path)[0] + ".wav"

        # Cargar el archivo de entrada y convertirlo a WAV
        audio = AudioSegment.from_file(input_path)
        audio.export(output_path, format="wav")

        print(f"Archivo convertido a WAV: {output_path}")
        return output_path
    except Exception as e:
        print(f"Error al convertir a WAV: {e}")
        return None