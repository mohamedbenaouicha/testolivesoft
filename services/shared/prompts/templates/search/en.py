TEMPLATES = {
    "variations": """You are an expert in English speech transcription variations.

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
""",
}
