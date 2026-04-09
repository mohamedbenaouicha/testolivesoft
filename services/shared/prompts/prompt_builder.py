class Prompter:
    SUPPORTED_LANGUAGES = {"ar", "en", "fr"}
    DEFAULT_LANGUAGE = "ar"

    def __init__(self, language: str = "ar"):
        self.language = self._normalize_language(language)
        self.templates = {
            "ar": {
                "summary_chunk": (
                    "إليك مقطع تفريغ من المصدر {source}:\n\n"
                    "{chunk}\n\n"
                    "قدّم ملخّصًا موجزًا باللغة العربية فقط.\n"
                    "اكتب الإجابة بصيغة Markdown فقط.\n"
                    "استخدم ## للعناوين الفرعية، ** للنقاط المهمة، - للقوائم.\n"
                    "لا تبدأ بعنوان رئيسي."
                ),
                "summary_first_chunk": (
                    "إليك مقطع تفريغ من المصدر {source} بين {start_hour} و {end_hour}:\n\n"
                    "{chunk}\n\n"
                    "قدّم ملخّصًا موجزًا باللغة العربية فقط.\n"
                    "اكتب الإجابة بصيغة Markdown فقط.\n"
                    "ابدأ بعنوان رئيسي: # الملخص من الساعة {start_hour} - {end_hour}\n"
                    "استخدم ## للعناوين الفرعية، ** للنقاط المهمة، - للقوائم."
                ),
                "evaluation": (
                    "أنت خبير إعلامي. قيّم جودة المحتوى التحريري (وليس أسلوب الكتابة) في النص التالي:\n\n"
                    "{accumulated}\n\n"
                    "قدّم الإيجابيات والسلبيات واقتراحات عملية باللغة العربية.\n"
                    "اكتب الإجابة بصيغة Markdown فقط.\n"
                    "ابدأ بعنوان # تقييم المحتوى\n"
                    "استخدم ## الإيجابيات، ## السلبيات، ## التوصيات كعناوين فرعية.\n"
                    "استخدم - للقوائم و ** للنقاط المهمة."
                ),
                "topic_extraction": (
                    "استخرج الموضوع الرئيسي من النص واختر موضوعًا واحدًا فقط من القائمة.\n"
                    "أجب فقط باسم الموضوع كما هو مكتوب في القائمة، دون أي إضافات.\n\n"
                    "النص:\n{text}\n\n"
                    "قائمة المواضيع:\n[{topics}]\n"
                ),
            },
            "en": {
                "summary_chunk": (
                    "Here is a transcript chunk from source {source}:\n\n"
                    "{chunk}\n\n"
                    "Write a concise summary in English only.\n"
                    "Return the answer in Markdown format only.\n"
                    "Use ## for subheadings, ** for key points, - for lists.\n"
                    "Do not add a main title at the beginning."
                ),
                "summary_first_chunk": (
                    "Here is a transcript chunk from source {source} between {start_hour} and {end_hour}:\n\n"
                    "{chunk}\n\n"
                    "Write a concise summary in English only.\n"
                    "Return the answer in Markdown format only.\n"
                    "Start with a main title: # Summary from {start_hour} - {end_hour}\n"
                    "Use ## for subheadings, ** for key points, - for lists."
                ),
                "evaluation": (
                    "You are a media analyst. Evaluate the editorial content quality (not writing style) below.\n\n"
                    "{accumulated}\n\n"
                    "Provide strengths, weaknesses, and actionable suggestions in English.\n"
                    "Return the answer in Markdown format only.\n"
                    "Start with title: # Content Evaluation\n"
                    "Use ## Strengths, ## Weaknesses, ## Recommendations as subheadings.\n"
                    "Use - for lists and ** for key points."
                ),
                "topic_extraction": (
                    "Extract the main topic from the text. Select exactly one topic from the provided list.\n"
                    "Reply with only the exact topic label from the list, with no extra words.\n\n"
                    "Text:\n{text}\n\n"
                    "Topic list:\n[{topics}]\n"
                ),
            },
            "fr": {
                "summary_chunk": (
                    "Voici un extrait de transcription de la source {source} :\n\n"
                    "{chunk}\n\n"
                    "Rédige un résumé concis en français uniquement.\n"
                    "Retourne la réponse en Markdown uniquement.\n"
                    "Utilise ## pour les sous-titres, ** pour les points clés, - pour les listes.\n"
                    "Ne mets pas de titre principal au début."
                ),
                "summary_first_chunk": (
                    "Voici un extrait de transcription de la source {source} entre {start_hour} et {end_hour} :\n\n"
                    "{chunk}\n\n"
                    "Rédige un résumé concis en français uniquement.\n"
                    "Retourne la réponse en Markdown uniquement.\n"
                    "Commence par un titre principal : # Résumé de {start_hour} - {end_hour}\n"
                    "Utilise ## pour les sous-titres, ** pour les points clés, - pour les listes."
                ),
                "evaluation": (
                    "Tu es analyste média. Évalue la qualité éditoriale du contenu (pas le style d'écriture) :\n\n"
                    "{accumulated}\n\n"
                    "Fournis points forts, points faibles et recommandations actionnables en français.\n"
                    "Retourne la réponse en Markdown uniquement.\n"
                    "Commence par le titre : # Évaluation du Contenu\n"
                    "Utilise ## Points Forts, ## Points Faibles, ## Recommandations comme sous-titres.\n"
                    "Utilise - pour les listes et ** pour les points importants."
                ),
                "topic_extraction": (
                    "Extrait le sujet principal du texte. Choisis exactement un seul sujet dans la liste.\n"
                    "Réponds uniquement avec le libellé exact du sujet, sans ajout.\n\n"
                    "Texte :\n{text}\n\n"
                    "Liste des sujets :\n[{topics}]\n"
                ),
            },
        }

    @staticmethod
    def _normalize_language(language: str | None) -> str:
        value = (language or "en").strip().lower().replace("_", "-")
        if "-" in value:
            value = value.split("-", 1)[0]
        if not value:
            return Prompter.DEFAULT_LANGUAGE
        if value not in Prompter.SUPPORTED_LANGUAGES:
            return Prompter.DEFAULT_LANGUAGE
        return value

    def generate(self, key: str, **kwargs) -> str:
        lang = self._normalize_language(kwargs.get("output_language") or self.language)
        language_templates = self.templates.get(lang) or self.templates[self.DEFAULT_LANGUAGE]
        if key not in language_templates:
            raise ValueError(f"Prompt key not found: {key}")
        return language_templates[key].format(**kwargs)