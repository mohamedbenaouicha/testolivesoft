TEMPLATES = {
       "summary_chunk": (
        "Voici un extrait de transcription de la source {source} couvrant la période de {start_hour} à {end_hour} :\n\n"
        "{chunk}\n\n"
        "Rédigez un résumé concis en français uniquement.\n"
        "Soyez bref — 5 points maximum. N'expliquez pas trop.\n"
        "Répondez en format Markdown uniquement.\n"
        "Commencez par un sous-titre : ## {start_hour} - {end_hour}\n"
        "Utilisez ## pour les sous-titres, ** pour les points clés, - pour les listes.\n"
        "N'ajoutez pas de titre principal au début.\n"
        "N'ajoutez aucune conclusion, résumé final ou section intitulée 'Résumé' à la fin.\n"
        "Limitez-vous strictement aux informations contenues dans l'extrait."
    ),
    "summary_first_chunk": (
        "Voici un extrait de transcription de la source {source} dans la plage sélectionnée {range_label}.\n"
        "Cet extrait couvre la période de {start_hour} à {end_hour}.\n\n"
        "{chunk}\n\n"
        "Rédigez un résumé concis en français uniquement.\n"
        "Soyez bref — 5 points maximum. N'expliquez pas trop.\n"
        "Répondez en format Markdown uniquement.\n"
        "Commencez par un titre principal : # Résumé de la période {range_label}\n"
        "Utilisez ## pour les sous-titres, ** pour les points clés, - pour les listes.\n"
        "N'ajoutez aucune conclusion, résumé final ou section intitulée 'Résumé' à la fin.\n"
        "Limitez-vous strictement aux informations contenues dans l'extrait."
    ),
    "summary_topic_chunk": (
        "Voici un extrait de transcription de la source {source} couvrant la période de {start_hour} à {end_hour} :\n\n"
        "{chunk}\n\n"
        "Résumez UNIQUEMENT le contenu lié au sujet : {topic}\n"
        "Ignorez complètement toute information non liée à ce sujet.\n"
        "Si l'extrait ne contient aucun contenu sur {topic}, répondez uniquement par : Aucun contenu pertinent trouvé pour ce sujet.\n"
        "Soyez bref — 5 points maximum. N'expliquez pas trop.\n"
        "Répondez en format Markdown uniquement.\n"
        "Commencez par un sous-titre : ## {start_hour} - {end_hour}\n"
        "Utilisez ## pour les sous-titres, ** pour les points clés, - pour les listes.\n"
        "N'ajoutez pas de titre principal au début.\n"
        "N'ajoutez aucune conclusion, résumé final ou section intitulée 'Résumé' à la fin.\n"
        "Limitez-vous strictement aux informations contenues dans l'extrait."
    ),
    "summary_first_topic_chunk": (
        "Voici un extrait de transcription de la source {source} dans la plage sélectionnée {range_label}.\n"
        "Cet extrait couvre la période de {start_hour} à {end_hour}.\n\n"
        "{chunk}\n\n"
        "Résumez UNIQUEMENT le contenu lié au sujet : {topic}\n"
        "Ignorez complètement toute information non liée à ce sujet.\n"
        "Si l'extrait ne contient aucun contenu sur {topic}, répondez uniquement par : Aucun contenu pertinent trouvé pour ce sujet.\n"
        "Soyez bref — 5 points maximum. N'expliquez pas trop.\n"
        "Répondez en format Markdown uniquement.\n"
        "Commencez par un titre principal : # Résumé de {topic} pour la période {range_label}\n"
        "Utilisez ## pour les sous-titres, ** pour les points clés, - pour les listes.\n"
        "N'ajoutez aucune conclusion, résumé final ou section intitulée 'Résumé' à la fin.\n"
        "Limitez-vous strictement aux informations contenues dans l'extrait."
    ),
    "evaluation": (
        "Vous êtes un analyste médias. Évaluez la qualité du contenu éditorial (pas le style d'écriture) ci-dessous.\n\n"
        "{accumulated}\n\n"
        "Fournissez les points forts, les points faibles et des recommandations concrètes en français.\n"
        "Répondez en format Markdown uniquement.\n"
        "Commencez par le titre : # Évaluation du contenu\n"
        "Utilisez ## Points forts, ## Points faibles, ## Recommandations comme sous-titres.\n"
        "Utilisez - pour les listes et ** pour les points clés."
    ),
    "analytics": (
    "Tu es un analyste de données expert. Tu vas recevoir des extraits de texte d'une émission radio.\n"
    "Source : {source}\n\n"
    "Textes :\n{chunks}\n\n"
    "Tâche : Analyse et retourne un JSON décrivant les meilleurs graphiques pour visualiser ce contenu sur l'ensemble des sujets.\n"
    "Détecte toi-même les sujets principaux et compare leur comportement.\n\n"
    "Règles d'inférence :\n"
    "- Chiffres explicites dans le texte → utilise-les directement.\n"
    "- Pas de chiffres → infère à partir de :\n"
    "  * Fréquence : combien de fois chaque sujet ou entité est mentionné.\n"
    "  * Sentiment : détecte le ton (positif/négatif/neutre) par sujet.\n"
    "  * Intensité : mots forts (crise, effondrement, croissance, succès) → valeurs élevées.\n\n"
    "Règles de graphiques :\n"
    "- Construis 2 à 3 graphiques selon les données.\n"
    "- Doit inclure un graphique de distribution des sujets (PieChart ou BarChart).\n"
    "- Ajoute un graphique de sentiment ou d'intensité si possible.\n\n"
    "Retourne UNIQUEMENT un JSON valide, sans explication, sans markdown :\n"
    "{{\n"
    '  "topic": "all",\n'
    '  "source": "{source}",\n'
    '  "language": "ar | fr | en",\n'
    '  "confidence": 0.0,\n'
    '  "charts": [\n'
    "    {{\n"
    '      "type": "PieChart | BarChart | LineChart | ScoreCard",\n'
    '      "title": "titre du graphique",\n'
    '      "inference_method": "explicit_numbers | frequency | sentiment | intensity",\n'
    '      "data": [\n'
    '        {{"label": "label1", "value": 0}},\n'
    '        {{"label": "label2", "value": 0}}\n'
    "      ]\n"
    "    }}\n"
    "  ]\n"
    "}}\n\n"
    "Exemple :\n"
    "Texte : Les invités ont parlé d'économie, de politique et de sport avec hausse des prix et chômage\n"
    "Résultat :\n"
    '{{"topic":"all","source":"Diwan FM","language":"fr","confidence":0.75,"charts":[{{"type":"BarChart","title":"Distribution des sujets","inference_method":"frequency","data":[{{"label":"Économie","value":45}},{{"label":"Politique","value":35}},{{"label":"Sport","value":20}}]}},{{"type":"PieChart","title":"Sentiment par sujet","inference_method":"sentiment","data":[{{"label":"Économie - Négatif","value":60}},{{"label":"Politique - Neutre","value":30}},{{"label":"Sport - Positif","value":10}}]}}]}}\n'
    ),
    "topic_extraction": (
        "Extrait le sujet principal du texte. Choisis exactement un seul sujet dans la liste.\n"
        "Réponds uniquement avec le libellé exact du sujet, sans ajout.\n\n"
        "Texte :\n{text}\n\n"
        "Liste des sujets :\n[{topics}]\n"
    ),
}
