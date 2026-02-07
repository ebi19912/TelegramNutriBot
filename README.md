
Project Overview: TelegramNutriBot is a specialized conversational agent designed to provide expert-level nutritional guidance. Unlike general-purpose chatbots, this bot follows a clinical workflow to collect essential user parameters before generating tailored advice.

Key Technical Features:

Structured Data Collection: Implements a multi-stage ConversationHandler to capture age, gender, weight, height, activity level, and health goals, ensuring the AI has sufficient context for precise recommendations.

Gemini Pro Integration: Leverages advanced Large Language Models (LLMs) to process user queries and generate responses grounded in the Krause's Food & the Nutrition Care Process textbook.

Localized Advice: The prompt engineering ensures that dietary recommendations prioritize Persian/Iranian cuisine while maintaining clinical accuracy.

State Management: Efficiently uses context.user_data to maintain user state across the conversation, allowing for seamless multi-turn interactions.

Robust Control: Includes /restart and /cancel commands for better session management and user experience (UX).

Technical Stack:

Language: Python.

AI Engine: Google Generative AI (Gemini Pro).

Bot Framework: python-telegram-bot (v20+).

Architecture: Asynchronous Event-Driven Programming.
