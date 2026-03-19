from django.test import SimpleTestCase

from .language_service import build_assistant_response, correct_english, detect_language


class LanguageServiceTests(SimpleTestCase):
    def test_detects_english_text(self):
        detected_language, confidence = detect_language("I am learning English today")
        self.assertEqual(detected_language, "English")
        self.assertGreater(confidence, 0.5)

    def test_corrects_basic_english(self):
        self.assertEqual(correct_english("i dont like rain"), "I don't like rain.")

    def test_greeting_gets_project_greeting(self):
        response = build_assistant_response(
            original_text="hi",
            english_text="Hi.",
            detected_lang="English",
            correction_needed=False,
            history=[],
        )

        self.assertIn("Hello. I'm ready when you are.", response["display_text"])
        self.assertIn("I've got your back.", response["display_text"])

    def test_translation_includes_natural_and_simple_versions(self):
        response = build_assistant_response(
            original_text="मला इंग्रजी शिकायचं आहे",
            english_text="I want to learn English.",
            detected_lang="Marathi",
            correction_needed=False,
            history=[],
        )

        self.assertIn("✅ Natural English", response["display_text"])
        self.assertIn("💡 Simpler version", response["display_text"])

    def test_correction_format_is_visible(self):
        response = build_assistant_response(
            original_text="I am go to market yesterday",
            english_text="I went to the market yesterday.",
            detected_lang="English",
            correction_needed=True,
            history=[],
        )

        self.assertIn("✅ Correct Sentence", response["display_text"])
        self.assertIn("💡 Explanation", response["display_text"])
        self.assertIn("✨ Better/Natural Version", response["display_text"])

    def test_question_gets_friend_like_reply(self):
        response = build_assistant_response(
            original_text="Do you have another trick?",
            english_text="Do you have another trick?",
            detected_lang="English",
            correction_needed=False,
            history=[],
        )

        self.assertIn("A simple trick is to speak in short sentences first", response["speech_text"])
