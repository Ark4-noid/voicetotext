from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
from .models import VoiceToText
from .utils import transcribir_audio, procesar_con_gemini, generar_pdf, convertir_a_wav
import os


class VoiceToTextUploadView(APIView):
    def post(self, request, *args, **kwargs):
        tipo = request.data.get('tipo')
        archivo = request.FILES.get('archivo')

        if not tipo or not archivo:
            return Response(
                {"error": "Debe proporcionar 'tipo' y 'archivo'."},
                status=status.HTTP_400_BAD_REQUEST
            )

        voice_to_text = VoiceToText.objects.create(tipo=tipo, archivo=archivo)
        audio_path = voice_to_text.archivo.path

        # Convertir audio a formato WAV y transcribir
        audio_wav_path = convertir_a_wav(audio_path)
        transcripcion = transcribir_audio(audio_wav_path)

        if transcripcion:
            voice_to_text.transcripcion = transcripcion
            voice_to_text.save()

            # Enviar la transcripción a Gemini
            gemini_respuesta = procesar_con_gemini(transcripcion)

            # Generar un PDF con la respuesta de Gemini
            pdf_path = f"media/pdf/ficha_{voice_to_text.id}.pdf"
            generar_pdf(gemini_respuesta, pdf_path)

            # Retornar la respuesta completa
            return Response(
                {
                    "message": "Archivo subido, transcrito y procesado con éxito.",
                    "data": {
                        "id": voice_to_text.id,
                        "tipo": voice_to_text.tipo,
                        "archivo_url": voice_to_text.archivo.url,
                        "transcripcion": transcripcion,
                        "gemini_respuesta": gemini_respuesta,
                        "pdf_url": f"/{pdf_path}",
                        "created_at": voice_to_text.created_at,
                    }
                },
                status=status.HTTP_201_CREATED
            )

        return Response(
            {"error": "No se pudo procesar el archivo."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

class VoiceToTextProcessView(APIView):
    """
    Vista para procesar la transcripción con Gemini y generar un PDF.
    """

    def get(self, request, pk, *args, **kwargs):
        try:
            # Recuperamos el registro correspondiente
            voice_to_text = VoiceToText.objects.get(pk=pk)

            if not voice_to_text.transcripcion:
                return Response(
                    {"error": "La transcripción aún no está disponible."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            # Procesar con Gemini para generar la ficha
            ficha = procesar_con_gemini(voice_to_text.transcripcion)

            # Generar el PDF
            pdf_directory = os.path.join(settings.MEDIA_ROOT, "fichas")
            os.makedirs(pdf_directory, exist_ok=True)  # Crea el directorio si no existe
            pdf_path = os.path.join(pdf_directory, f"{voice_to_text.id}_ficha.pdf")
            generar_pdf(ficha, pdf_path)

            # Retornar la respuesta con la URL del PDF
            return Response(
                {
                    "message": "Ficha generada exitosamente.",
                    "ficha_url": request.build_absolute_uri(f"{settings.MEDIA_URL}fichas/{voice_to_text.id}_ficha.pdf"),
                },
                status=status.HTTP_200_OK
            )
        except VoiceToText.DoesNotExist:
            return Response(
                {"error": "No se encontró el registro solicitado."},
                status=status.HTTP_404_NOT_FOUND
            )
