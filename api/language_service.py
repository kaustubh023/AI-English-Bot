from deep_translator import GoogleTranslator
import re


LANGUAGE_CODES = {
    "Hindi": "hi",
    "Marathi": "mr",
    "English": "en",
}

GREETING_WORDS = {"hi", "hello", "hey", "good morning", "good evening", "good afternoon"}


def detect_language(text):
    if not text or not text.strip():
        return "unknown", 0.0

    normalized = text.strip()

    try:
        devanagari_chars = sum(1 for char in normalized if 0x0900 <= ord(char) <= 0x097F)
        if devanagari_chars > len(normalized) * 0.3:
            marathi_markers = [
                "\u0906\u0939\u0947",
                "\u0906\u0939\u0947\u0924",
                "\u092e\u0940",
                "\u0906\u0923\u093f",
                "\u0928\u093e\u0939\u0940",
            ]
            hindi_markers = [
                "\u0939\u0948",
                "\u0939\u0948\u0902",
                "\u092e\u0948\u0902",
                "\u0914\u0930",
                "\u0928\u0939\u0940\u0902",
            ]

            marathi_score = sum(1 for word in marathi_markers if word in normalized)
            hindi_score = sum(1 for word in hindi_markers if word in normalized)

            if marathi_score > hindi_score:
                return "Marathi", min(0.6 + marathi_score * 0.08, 0.95)
            if hindi_score > marathi_score:
                return "Hindi", min(0.6 + hindi_score * 0.08, 0.95)
            return "Hindi", 0.6

        return "English", 0.9
    except Exception as error:
        print(f"Language detection error: {error}")
        return "unknown", 0.0


def translate_to_english(text, source_lang="auto"):
    if not text or not text.strip():
        return text

    try:
        if source_lang in LANGUAGE_CODES and source_lang != "English":
            translator = GoogleTranslator(source=LANGUAGE_CODES[source_lang], target="en")
        else:
            translator = GoogleTranslator(source="auto", target="en")

        translation = translator.translate(text)
        return translation if translation else text
    except Exception as error:
        print(f"Translation error: {error}")
        return text


def correct_english(text):
    corrections = {
        r"\bi\b": "I",
        r"\bdont\b": "don't",
        r"\bdoesnt\b": "doesn't",
        r"\bcant\b": "can't",
        r"\bwont\b": "won't",
        r"\bim\b": "I'm",
        r"\bive\b": "I've",
        r"\bid\b": "I'd",
        r"\byoure\b": "you're",
        r"\bhes\b": "he's",
        r"\bshes\b": "she's",
        r"\btheyre\b": "they're",
        r"\bisnt\b": "isn't",
        r"\barent\b": "aren't",
        r"\bwasnt\b": "wasn't",
        r"\bwerent\b": "weren't",
        r"\bhows\b": "how's",
        r"\bwhats\b": "what's",
        r"\bwheres\b": "where's",
        r"\bwhys\b": "why's",
        r"\bcouldnt\b": "couldn't",
        r"\bwouldnt\b": "wouldn't",
        r"\bshouldnt\b": "shouldn't",
    }

    corrected = text.strip()
    for pattern, replacement in corrections.items():
        corrected = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)

    corrected = re.sub(r"\s+", " ", corrected).strip()
    if corrected:
        corrected = corrected[0].upper() + corrected[1:]
    if corrected and corrected[-1] not in ".!?":
        corrected += "."
    return corrected


def get_explanation(original_text, corrected_text):
    if original_text == corrected_text:
        return "This sentence is already clear."

    explanations = []
    if original_text and original_text[0].islower() and corrected_text and corrected_text[0].isupper():
        explanations.append("The sentence should start with a capital letter.")
    if re.search(r"\bi\b", original_text, flags=re.IGNORECASE) and "I" in corrected_text:
        explanations.append("The word 'I' is always capitalized.")
    if corrected_text.endswith((".", "!", "?")) and not original_text.endswith((".", "!", "?")):
        explanations.append("I added punctuation at the end.")
    if "'" in corrected_text and "'" not in original_text:
        explanations.append("I fixed a contraction, like don't or I'm.")

    if not explanations:
        return "Just a small change to make it sound more natural."
    return " ".join(explanations)


def simplify_english(text):
    simplified = text.strip()
    simplified = re.sub(r"\bwould like to\b", "want to", simplified, flags=re.IGNORECASE)
    simplified = re.sub(r"\bI am going to\b", "I will", simplified, flags=re.IGNORECASE)
    simplified = re.sub(r"\bdo not\b", "don't", simplified, flags=re.IGNORECASE)
    simplified = re.sub(r"\bcannot\b", "can't", simplified, flags=re.IGNORECASE)
    return simplified


def normalize_text(text):
    return (text or "").strip().lower()


def is_greeting(text):
    return normalize_text(text).rstrip(".!?") in GREETING_WORDS


def is_how_are_you(text):
    normalized = normalize_text(text)
    return "how are you" in normalized or "how're you" in normalized


def extract_name(text):
    match = re.search(r"\bmy name is ([A-Za-z]+)\b", text, flags=re.IGNORECASE)
    if match:
        return match.group(1).capitalize()
    return ""


def is_question(text):
    normalized = normalize_text(text)
    return normalized.endswith("?") or normalized.startswith(
        ("what", "why", "how", "when", "where", "who", "do", "does", "did", "can", "could", "would", "will", "is", "are")
    )


def summarize_history(history):
    if not history:
        return []

    return [
        {"speaker": item.get("speaker", ""), "text": item.get("text", "")}
        for item in history[-6:]
    ]


def classify_user_input(detected_lang, original_text, english_text, correction_needed):
    normalized_original = normalize_text(original_text)
    normalized_english = normalize_text(english_text)
    word_count = len(normalized_english.rstrip(".!?").split())

    if is_how_are_you(normalized_original) or is_how_are_you(normalized_english):
        return "how_are_you"
    if is_greeting(normalized_original) or is_greeting(normalized_english):
        return "greeting"
    if extract_name(english_text):
        return "name_intro"
    if detected_lang in {"Hindi", "Marathi"}:
        return "translated_input"
    if correction_needed:
        return "grammar_help"
    if is_question(english_text):
        return "question"
    if word_count <= 3:
        return "short_input"
    return "strong_english"


def choose_emotion(user_input_type):
    emotion_map = {
        "greeting": "confident",
        "how_are_you": "attentive",
        "name_intro": "attentive",
        "question": "curious",
        "translated_input": "attentive",
        "grammar_help": "encouraging",
        "short_input": "guiding",
        "strong_english": "confident",
    }
    return emotion_map.get(user_input_type, "curious")


def voice_tone_for_emotion(emotion):
    tone_map = {
        "confident": "steady",
        "encouraging": "supportive",
        "attentive": "calm",
        "curious": "precise",
        "guiding": "measured",
    }
    return tone_map.get(emotion, "calm")


def animation_for_emotion(emotion):
    return f"assistant_{emotion}"


def build_jarvis_touch(user_input_type):
    touches = {
        "grammar_help": "You're close. Let's improve it.",
        "translated_input": "Got it. Let's turn that into natural English.",
        "question": "Good question.",
        "strong_english": "That works nicely.",
        "short_input": "Shall we refine that a bit?",
    }
    return touches.get(user_input_type, "I've got your back.")


def build_friend_reply(user_input_type, english_text, history):
    if user_input_type == "greeting":
        return "Hello. I'm ready when you are. Let's improve your English."
    if user_input_type == "how_are_you":
        return "I'm doing well, thank you. How are you today?"
    if user_input_type == "name_intro":
        name = extract_name(english_text)
        return f"Nice to meet you, {name}. What would you like to talk about?"
    if user_input_type == "question":
        normalized = normalize_text(english_text)
        if "another trick" in normalized or "tip" in normalized:
            return "Yes. A simple trick is to speak in short sentences first, then build from there."
        if "your name" in normalized:
            return "You can call me your English partner."
        if "how are you" in normalized:
            return "I'm doing well, thank you. Ready for another round."
        if "what do you say" in normalized:
            return "I say we keep it simple and make your English sound natural."
        if "can you hear" in normalized or "did you hear" in normalized:
            return "Yes, when the recording is clear, I can follow you."
        return "Good question. Let's work through it together."
    if user_input_type == "translated_input":
        return f"I understood you. Here's the natural English version: {english_text}"
    if user_input_type == "grammar_help":
        return "Good attempt. I understood what you meant."
    if user_input_type == "strong_english":
        return f"Nice. That sentence works: {english_text}"
    if user_input_type == "short_input":
        if history:
            return "I follow you. Can you tell me a little more?"
        return "I'm with you. Tell me a bit more."
    return "I'm listening."


def build_follow_up(user_input_type):
    follow_ups = {
        "how_are_you": "Reply in one full sentence.",
        "name_intro": "Tell me something about yourself.",
        "question": "Now tell me your answer in English too.",
        "translated_input": "Now try saying it once in English.",
        "grammar_help": "Try the improved sentence once more.",
        "strong_english": "Add one more detail.",
        "short_input": "Give me one more sentence.",
    }
    return follow_ups.get(user_input_type, "")


def build_grammar_notes(original_text, english_text, correction_needed, detected_lang):
    if not original_text:
        return []

    if detected_lang in {"Hindi", "Marathi"}:
        simpler = simplify_english(english_text)
        return [
            {"title": "✅ Natural English", "detail": english_text},
            {"title": "💡 Simpler version", "detail": simpler},
        ]

    if correction_needed:
        return [
            {"title": "✅ Correct sentence", "detail": english_text},
            {"title": "💡 Explanation", "detail": get_explanation(original_text, english_text)},
            {"title": "✨ Better version", "detail": simplify_english(english_text)},
        ]

    return [
        {"title": "✅ Correct sentence", "detail": english_text},
        {"title": "💡 Explanation", "detail": "This already sounds good."},
        {"title": "✨ Better version", "detail": simplify_english(english_text)},
    ]


def build_display_text(friend_reply, user_input_type, english_text, original_text, detected_lang, correction_needed):
    jarvis_touch = build_jarvis_touch(user_input_type)
    lines = [friend_reply, "", jarvis_touch]

    if detected_lang in {"Hindi", "Marathi"}:
        simpler = simplify_english(english_text)
        lines.extend(
            [
                "",
                "✅ Natural English",
                english_text,
                "",
                "💡 Simpler version",
                simpler,
            ]
        )
    elif correction_needed:
        lines.extend(
            [
                "",
                "✅ Correct Sentence",
                english_text,
                "",
                "💡 Explanation",
                get_explanation(original_text, english_text),
                "",
                "✨ Better/Natural Version",
                simplify_english(english_text),
            ]
        )

    return "\n".join(lines).strip()


def build_speech_text(friend_reply, user_input_type, english_text, original_text, detected_lang, correction_needed):
    parts = [friend_reply]

    if detected_lang in {"Hindi", "Marathi"}:
        parts.append(f"In natural English, you can say: {english_text}")
        parts.append(f"A simpler version is: {simplify_english(english_text)}")
    elif correction_needed:
        parts.append(f"The correct sentence is: {english_text}")
        parts.append(get_explanation(original_text, english_text))
        parts.append(f"A more natural version is: {simplify_english(english_text)}")

    follow_up = build_follow_up(user_input_type)
    if follow_up:
        parts.append(follow_up)

    return " ".join(part for part in parts if part).strip()


def build_assistant_response(original_text, english_text, detected_lang, correction_needed, history=None):
    history = summarize_history(history or [])
    user_input_type = classify_user_input(
        detected_lang,
        original_text,
        english_text,
        correction_needed,
    )
    emotion = choose_emotion(user_input_type)
    friend_reply = build_friend_reply(user_input_type, english_text, history)
    display_text = build_display_text(
        friend_reply,
        user_input_type,
        english_text,
        original_text,
        detected_lang,
        correction_needed,
    )
    speech_text = build_speech_text(
        friend_reply,
        user_input_type,
        english_text,
        original_text,
        detected_lang,
        correction_needed,
    )

    return {
        "text": display_text,
        "display_text": display_text,
        "speech_text": speech_text,
        "emotion": emotion,
        "animation": animation_for_emotion(emotion),
        "voice_tone": voice_tone_for_emotion(emotion),
        "correction_note": f"Better English: {english_text}" if correction_needed or detected_lang in {"Hindi", "Marathi"} else "",
        "learning_tip": "Keep going. Short sentences first, then refine them.",
        "user_input_type": user_input_type,
        "grammar_notes": build_grammar_notes(
            original_text,
            english_text,
            correction_needed,
            detected_lang,
        ),
    }
