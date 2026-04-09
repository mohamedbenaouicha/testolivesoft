TEMPLATES = {
       "summary_chunk": (
        "Here is a transcript chunk from source {source} covering {start_hour} to {end_hour}:\n\n"
        "{chunk}\n\n"
        "Write a concise summary in English only.\n"
        "Be brief — maximum 5 bullet points. Do not over-explain.\n"
        "Return the answer in Markdown format only.\n"
        "Start with a subheading: ## {start_hour} - {end_hour}\n"
        "Use ## for subheadings, ** for key points, - for lists.\n"
        "Do not add a main title at the beginning.\n"
        "Do not add any conclusion, closing summary, or section named 'Summary' at the end.\n"
        "Stick strictly to information present in the chunk."
    ),
    "summary_first_chunk": (
        "Here is a transcript chunk from source {source} within the selected range {range_label}.\n"
        "This chunk covers {start_hour} to {end_hour}.\n\n"
        "{chunk}\n\n"
        "Write a concise summary in English only.\n"
        "Be brief — maximum 5 bullet points. Do not over-explain.\n"
        "Return the answer in Markdown format only.\n"
        "Start with a main title: ## Summary for {range_label}\n"
        "Use ## for subheadings, ** for key points, - for lists.\n"
        "Do not add any conclusion, closing summary, or section named 'Summary' at the end.\n"
        "Stick strictly to information present in the chunk."
    ),
    "summary_topic_chunk": (
        "Here is a transcript chunk from source {source} covering {start_hour} to {end_hour}:\n\n"
        "{chunk}\n\n"
        "Summarize ONLY content related to the topic: {topic}\n"
        "Completely ignore any information unrelated to this topic.\n"
        "If the chunk contains no content about {topic}, reply only with: No relevant content found for this topic.\n"
        "Be brief — maximum 5 bullet points. Do not over-explain.\n"
        "Return the answer in Markdown format only.\n"
        "Start with a subheading: ## {start_hour} - {end_hour}\n"
        "Use ## for subheadings, ** for key points, - for lists.\n"
        "Do not add a main title at the beginning.\n"
        "Do not add any conclusion, closing summary, or section named 'Summary' at the end.\n"
        "Stick strictly to information present in the chunk."
    ),
    "summary_first_topic_chunk": (
        "Here is a transcript chunk from source {source} within the selected range {range_label}.\n"
        "This chunk covers {start_hour} to {end_hour}.\n\n"
        "{chunk}\n\n"
        "Summarize ONLY content related to the topic: {topic}\n"
        "Completely ignore any information unrelated to this topic.\n"
        "If the chunk contains no content about {topic}, reply only with: No relevant content found for this topic.\n"
        "Be brief — maximum 5 bullet points. Do not over-explain.\n"
        "Return the answer in Markdown format only.\n"
        "Start with a main title: ## Summary of {topic} for {range_label}\n"
        "Use ## for subheadings, ** for key points, - for lists.\n"
        "Do not add any conclusion, closing summary, or section named 'Summary' at the end.\n"
        "Stick strictly to information present in the chunk."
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
    "analytics": (
    "You are an expert data analyst. You will receive text chunks from a radio broadcast.\n"
    "Source: {source}\n\n"
    "Texts:\n{chunks}\n\n"
    "Task: Analyze and return a JSON describing the best charts to visualize this content across all topics.\n"
    "Detect the main topics yourself and compare how each topic behaves.\n\n"
    "Inference rules:\n"
    "- Explicit numbers in text → use them directly.\n"
    "- No numbers → infer from:\n"
    "  * Frequency: how many times each topic or entity is mentioned.\n"
    "  * Sentiment: detect tone (positive/negative/neutral) per topic.\n"
    "  * Intensity: strong words (crisis, collapse, growth, success) → high values.\n\n"
    "Chart rules:\n"
    "- Build 2 to 3 charts depending on the data.\n"
    "- Must include a topic distribution chart (PieChart or BarChart).\n"
    "- Add a sentiment or intensity chart when possible.\n\n"
    "Return ONLY valid JSON, no explanation, no markdown:\n"
    "{{\n"
    '  "topic": "all",\n'
    '  "source": "{source}",\n'
    '  "language": "ar | fr | en",\n'
    '  "confidence": 0.0,\n'
    '  "charts": [\n'
    "    {{\n"
    '      "type": "PieChart | BarChart | LineChart | ScoreCard",\n'
    '      "title": "chart title",\n'
    '      "inference_method": "explicit_numbers | frequency | sentiment | intensity",\n'
    '      "data": [\n'
    '        {{"label": "label1", "value": 0}},\n'
    '        {{"label": "label2", "value": 0}}\n'
    "      ]\n"
    "    }}\n"
    "  ]\n"
    "}}\n\n"
    "Example:\n"
    "Text: Guests discussed economy, politics, and sports with rising prices and unemployment\n"
    "Output:\n"
    '{{"topic":"all","source":"Diwan FM","language":"en","confidence":0.75,"charts":[{{"type":"BarChart","title":"Topic distribution","inference_method":"frequency","data":[{{"label":"Economy","value":45}},{{"label":"Politics","value":35}},{{"label":"Sports","value":20}}]}},{{"type":"PieChart","title":"Topic sentiment","inference_method":"sentiment","data":[{{"label":"Economy - Negative","value":60}},{{"label":"Politics - Neutral","value":30}},{{"label":"Sports - Positive","value":10}}]}}]}}\n'
    ),

    "topic_extraction": (
        "Extract the main topic from the text. Select exactly one topic from the provided list.\n"
        "Reply with only the exact topic label from the list, with no extra words.\n\n"
        "Text:\n{text}\n\n"
        "Topic list:\n[{topics}]\n"
    ),
}
