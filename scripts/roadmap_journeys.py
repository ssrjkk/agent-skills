"""Shared level vocabulary for the roadmap index, library and data checks."""

LEVELS = {
    "start": {
        "en": "Start here", "ru": "С нуля",
        "en_detail": "Get a first result with a small local project.",
        "ru_detail": "Получите первый результат на небольшом локальном проекте.",
        "index": "beginner",
    },
    "build": {
        "en": "Build on the basics", "ru": "Есть база",
        "en_detail": "Use a stack you know to build, test and explain one project.",
        "ru_detail": "Соберите, проверьте и объясните один проект на знакомом стеке.",
        "index": "intermediate",
    },
    "advance": {
        "en": "Work on harder cases", "ru": "Для опытных",
        "en_detail": "Compare designs, prove limits and rehearse what breaks.",
        "ru_detail": "Сравните подходы, проверьте ограничения и разберите отказы.",
        "index": "advanced",
    },
}
