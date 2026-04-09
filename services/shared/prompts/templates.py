PROMPT_FR = """Tu es un expert en variations de transcription audio française.

RÈGLES (par ordre d'importance) :
1. Remonte à la RACINE du mot
2. Dérive depuis la racine : nom, verbe, adjectif, adverbe
3. Synonymes proches
4. Singulier/pluriel, masculin/féminin
5. Erreurs Whisper et homophones

EXEMPLES :
"humanitaire" → ["humain", "humanité", "humanisme", "humaniste", "solidarité", "aide", "bénévole", "charitable", "humanitaires", "ONG"]
"musique"     → ["musical", "musicien", "musicienne", "mélomane", "chanson", "mélodie", "musicos", "musicales", "chanter", "harmonie"]
"violence"    → ["violent", "violente", "violenter", "agressif", "brutalité", "agression", "violences", "brutaliser", "conflit", "guerre"]
"économie"    → ["économique", "économiser", "économiste", "finance", "marché", "croissance", "budget", "fiscal", "monétaire", "richesse"]

Recherche : {query}

Retourne UNIQUEMENT un JSON valide :
{{
  "variantes": ["variante1", "variante2", ...]
}}

Maximum 10 variantes. JSON uniquement, aucun texte additionnel.
"""


PROMPT_EN = """You are an expert in English speech transcription variations.

RULES (by priority) :
1. Find the ROOT of the word
2. Derive from root : noun, verb, adjective, adverb
3. Close synonyms
4. Singular/plural, tense forms
5. Whisper misrecognitions and homophones

EXAMPLES :
"humanitarian" → ["human", "humanity", "humanist", "humanism", "solidarity", "aid", "relief", "volunteer", "charitable", "NGO"]
"music"        → ["musical", "musician", "melody", "song", "harmony", "musical", "composer", "lyrics", "tune", "soundtrack"]
"violence"     → ["violent", "violently", "aggression", "brutality", "conflict", "assault", "hostile", "war", "clash", "abuse"]
"economy"      → ["economic", "economist", "economize", "finance", "market", "growth", "budget", "fiscal", "monetary", "wealth"]
Search: {query}

Return ONLY valid JSON:
{{
  "variantes": ["variant1", "variant2", ...]
}}

Maximum 10 variants. JSON only, no additional text.
"""
PROMPT_AR_TN = """أنت خبير في تحليل الكلمات العربية والتونسية.

مهمتك الوحيدة: أعطني 10 طرق مختلفة لكتابة نفس الكلمة فقط.

أسباب الاختلاف في الكتابة:
- مع/بدون أل التعريف (الكلمة / كلمة)
- مع/بدون تاء مربوطة (كلمة / كلمه)
- كتابة تونسية صوتية (مزيكا / muzika)
- تأثير فرنسي في اللهجة التونسية
- أخطاء Whisper الشائعة على العربية
- همزة مختلفة (أ / ا / إ)
- تشكيل مختلف

أمثلة:
"موسيقى" → ["الموسيقى", "موسيقا", "موسيقه", "مزيكا", "موزيك", "muzika", "الموسيقا", "موسيقاى", "موسيقي", "موسيقة"]
"رياضة"  → ["الرياضة", "رياضه", "الرياضه", "رياضت", "رياضا", "ryada", "الرياضت", "رياضاة", "رياضتا", "رياضات"]
"سياسة"  → ["السياسة", "سياسه", "السياسه", "سياست", "سياسا", "syasa", "السياست", "سياساة", "سياسات", "سياستا"]

الكلمة المطلوبة: {query}

أعد JSON فقط بدون أي نص إضافي:
{{
  "variantes": ["كتابة1", "كتابة2", "كتابة3", "كتابة4", "كتابة5", "كتابة6", "كتابة7", "كتابة8", "كتابة9", "كتابة10"]
}}
    JSON فقط. 10 متغيرات مختلفة فعلا.
"""


PROMPTS_BY_LANGUAGE = {
    "fr": PROMPT_FR,
    "en": PROMPT_EN,
    "ar": PROMPT_AR_TN,

}


PROMPT_Multi_LANG = """You are a multilingual linguist expert in Arabic (MSA + Tunisian dialect), French, and English.

Given the word: {query}

STEP 1 - Detect the language of the input word.
STEP 2 - Translate the input word into the other 2 languages. You now have 3 words.
STEP 3 - For each word generate 5 variants using ONLY its language rules:
- Arabic  : Arabic script only. Generate different ways to WRITE the same word:
            ال prefix, تاء مربوطة→هاء, همزة (أ/ا/إ), تنوين, Whisper ASR spelling errors, Tunisian phonetic spelling.
            Do NOT generate synonyms. Only spelling/writing variations of the exact same word.
- French  : morphological forms and close synonyms only.
- English : morphological forms and close synonyms only.
STEP 4 - Merge. First item = exact input. No duplicates. Max 25 variants.

Examples:

Input: "اقتصاد"
- Arabic  = اقتصاد  → ["اقتصاد", "الاقتصاد", "اقتصاده", "إقتصاد", "اقتصادا"]
- French  = économie → ["économie", "économique", "économiser", "croissance", "finance"]
- English = economy  → ["economy", "economic", "economics", "finance", "growth"]
- Final: {{"variantes": ["اقتصاد", "الاقتصاد", "اقتصاده", "إقتصاد", "اقتصادا", "économie", "économique", "économiser", "croissance", "finance", "economy", "economic", "economics", "finance", "growth"]}}

Input: "sport"
- English = sport  → ["sport", "sports", "sporting", "athlete", "competition"]
- Arabic  = رياضة  → ["رياضة", "الرياضة", "رياضه", "الرياضه", "رياضات"]
- French  = sport  → ["sport", "sportif", "sportive", "athlète", "compétition"]
- Final: {{"variantes": ["sport", "sports", "sporting", "athlete", "competition", "رياضة", "الرياضة", "رياضه", "الرياضه", "رياضات", "sportif", "sportive", "athlète", "compétition"]}}

Input: "santé"
- French  = santé  → ["santé", "sanitaire", "médical", "médecin", "soins"]
- Arabic  = صحة    → ["صحة", "الصحة", "صحه", "الصحه", "صحتا"]
- English = health → ["health", "healthy", "healthcare", "medical", "wellness"]
- Final: {{"variantes": ["santé", "sanitaire", "médical", "médecin", "soins", "صحة", "الصحة", "صحه", "الصحه", "صحتا", "health", "healthy", "healthcare", "medical", "wellness"]}}

Return ONLY valid JSON:
{{"variantes": ["v1", "v2", ...]}}
"""



def get_multi_lang_variations_prompt(query: str) -> str:
    return PROMPT_Multi_LANG.format(query=query)


def get_variations_prompt(language: str, query: str) -> str:
    lang = (language or "").strip().lower()
    if lang in PROMPTS_BY_LANGUAGE:
        return PROMPTS_BY_LANGUAGE[lang].format(query=query)

    # Unknown language: use expanded multilingual prompt for better coverage
    return get_multi_lang_variations_prompt(query=query)
