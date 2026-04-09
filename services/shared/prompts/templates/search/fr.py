TEMPLATES = {
    "variations": """Tu es un expert en variations de transcription audio française.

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
""",
}
