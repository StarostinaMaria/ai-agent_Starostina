import os
from gigachat import GigaChat
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()


def ask_llm(history, system_prompt):
    """Отправляет историю сообщений в GigaChat и возвращает текст ответа."""
    # Получаем ключ из переменной окружения
    api_key = os.getenv("GIGACHAT_KEY")

    if not api_key:
        return "Ошибка конфигурации: не задан GIGACHAT_KEY в файле .env"

    try:
        with GigaChat(credentials=api_key, verify_ssl_certs=False) as giga:

            messages = [{"role": "system", "content": system_prompt}]
            messages.extend(history)

            # Отправляем запрос
            response = giga.chat(
                {"messages": messages, "model": "GigaChat", "temperature": 0.7}
            )

            # Извлекаем ответ
            answer = response.choices[0].message.content
            return answer if answer else "Ошибка: Пустой ответ от модели."

    except Exception as e:
        return f"Ошибка API: {e}"
