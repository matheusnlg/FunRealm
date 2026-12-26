# FunRealm

**Gamified learning · Python · Kivy · AI-assisted feedback**

FunRealm is an academic quiz prototype focused on adapting feedback to player profiles and emotional cycles inspired by the **2Keys4Fun** gamification model. The purpose is to explore how interactive quizzes and personalized feedback can support learning.

> **Project status:** academic prototype. The original implementation is preserved for study and is not presented as a production-ready application. Compatibility with current SDK versions has not been revalidated.

## Features

- Multiple-choice quizzes with four options and one correct answer.
- Desktop-oriented graphical interface using Kivy layouts and widgets.
- Player-oriented feedback organized into emotional cycles.
- A configurable question bank in the Python source.
- OpenAI API integration for feedback generation, subject to configuration and service availability.

## Feedback model

| Profile | Emotional sequence |
| :--- | :--- |
| Hard Fun | Frustration → Fiero → Relief |
| Easy Fun | Curiosity → Surprise → Wonder → Awe |
| Serious Fun | Relaxation → Zen focus → Excitement |
| People Fun | Admiration → Amiero → Fun → Amici |

## Repository structure

| File | Purpose |
| :--- | :--- |
| [FunRealm.py](FunRealm.py) | Quiz application, interface, question bank and feedback logic. |
| README.md | Overview, setup notes and learning objectives. |

## Local setup notes

The original prototype was developed with Python 3, Kivy and the OpenAI Python library. Review the source and select compatible dependency versions before installing or running it in a virtual environment. An active API account may incur charges; an API key is not required just to study the documentation.

**Security:** never place API credentials in source files or commit them to Git. Before running the legacy prototype, adapt its API configuration to read your own credentials from the environment (for example, `OPENAI_API_KEY`), and ensure any previously exposed key has been revoked. Do not reuse credentials from repository history.

After reviewing the source, configuring dependencies and securing the credential, the historical entry point is:

```bash
python FunRealm.py
```

### Adding questions

The question bank uses entries containing a question, four possible answers, and the correct answer. For example:

```python
{
    "question": "Qual linguagem é usada neste projeto?",
    "options": ["Python", "Java", "Ruby", "C"],
    "correct": "Python"
}
```

## Resumo em português

O FunRealm é um protótipo acadêmico de quiz em Python e Kivy que explora a gamificação e a personalização de feedback para diferentes perfis de jogadores. O projeto combina perguntas de múltipla escolha, interface gráfica e ciclos emocionais inspirados no modelo 2Keys4Fun. Seu propósito é apoiar a investigação de abordagens educacionais interativas.

## Author

[Matheus Nascimento](https://github.com/matheusnlg) · Science & Technology, UFERSA.
