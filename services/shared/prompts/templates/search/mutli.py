
PROMPT_MULTI_LANG = """You are a multilingual linguist expert in Arabic, French, and English.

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