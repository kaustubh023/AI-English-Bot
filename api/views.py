import os
import json
import subprocess
import uuid

import whisper
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .language_service import (
    build_assistant_response,
    correct_english,
    detect_language,
    get_explanation,
    translate_to_english,
)


try:
    result = subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True, timeout=5)
    print(f"[views.py] FFmpeg available: {result.returncode == 0}")
except Exception as error:
    print(f"[views.py] FFmpeg error: {error}")


print("=" * 50)
print("Loading Whisper model...")
print("=" * 50)
try:
    try:
        model = whisper.load_model("tiny")
        print("Whisper tiny model loaded successfully.")
    except Exception as tiny_error:
        print(f"Whisper tiny model unavailable, falling back to base: {tiny_error}")
        model = whisper.load_model("base")
        print("Whisper base model loaded successfully.")
except Exception as error:
    print(f"Failed to load Whisper model: {error}")
    model = None
print("=" * 50)


@api_view(["GET", "POST"])
def test_endpoint(request):
    if request.method == "GET":
        return Response(
            {
                "message": "API is working!",
                "status": "success",
                "data": "Welcome to AI English Learning Assistant API",
            },
            status=status.HTTP_200_OK,
        )

    return Response(
        {
            "message": "Data received successfully",
            "status": "success",
            "received_data": request.data,
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(["POST"])
def process_audio(request):
    if model is None:
        return Response({"error": "Whisper model is not available."}, status=500)

    try:
        if "audio" not in request.FILES:
            return Response({"error": "No audio file supplied."}, status=400)

        audio_file = request.FILES["audio"]
        file_name = f"audio_{uuid.uuid4().hex}.webm"
        file_path = default_storage.save(f"uploads/{file_name}", ContentFile(audio_file.read()))
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)

        transcription = model.transcribe(full_path)
        original_text = transcription["text"].strip()

        if not original_text:
            return Response(
                {"error": "I could not hear enough speech in that recording. Please try again."},
                status=400,
            )

        detected_language, confidence = detect_language(original_text)

        raw_history = request.data.get("history", "[]")
        try:
            history = json.loads(raw_history)
            if not isinstance(history, list):
                history = []
        except Exception:
            history = []

        if detected_language in {"Marathi", "Hindi"}:
            english_text = translate_to_english(original_text, detected_language)
            correction_needed = False
            explanation = f"Translated from {detected_language} into English."
        else:
            english_text = correct_english(original_text)
            correction_needed = english_text != original_text
            explanation = (
                get_explanation(original_text, english_text)
                if correction_needed
                else "Your English looks good to me."
            )

        assistant_response = build_assistant_response(
            original_text=original_text,
            english_text=english_text,
            detected_lang=detected_language,
            correction_needed=correction_needed,
            history=history,
        )

        return Response(
            {
                "message": "Audio processed successfully",
                "status": "success",
                "file_name": file_name,
                "file_size": audio_file.size,
                "original_text": original_text,
                "english_text": english_text,
                "processed_text": english_text,
                "transcription": original_text,
                "detected_language": detected_language,
                "confidence": confidence,
                "explanation": explanation,
                "assistant_response_text": assistant_response["text"],
                "assistant_display_text": assistant_response["display_text"],
                "assistant_speech_text": assistant_response["speech_text"],
                "cat_response_text": assistant_response["text"],
                "emotion": assistant_response["emotion"],
                "animation": assistant_response["animation"],
                "voice_tone": assistant_response["voice_tone"],
                "correction_note": assistant_response["correction_note"],
                "grammar_notes": assistant_response["grammar_notes"],
                "learning_tip": assistant_response["learning_tip"],
                "user_input_type": assistant_response["user_input_type"],
                "response_audio": None,
            }
        )
    except Exception as error:
        import traceback

        traceback.print_exc()
        return Response({"error": str(error)}, status=500)
