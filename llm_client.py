import os
import time
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from dotenv import load_dotenv

load_dotenv()


def ask_llm(history, user_message, system_prompt):
    """Отправляет историю + текущий вопрос в GigaChat."""
    api_key = os.getenv("GIGACHAT_KEY")

    if not api_key:
        return "Ошибка: не задан GIGACHAT_KEY"

    # Модель берем из переменной окружения
    model_name = os.getenv("GIGACHAT_MODEL", "GigaChat-3-Ultra")

    for attempt in range(3):
        try:
            with GigaChat(
                credentials=api_key, verify_ssl_certs=False, timeout=60
            ) as giga:

                # 1. Системный промпт
                sys_role = MessagesRole.SYSTEM
                sys_msg = Messages(role=sys_role, content=system_prompt)
                messages = [sys_msg]

                # 2. История
                for msg in history:
                    content = msg.get("content", "").strip()
                    if content:
                        if msg["role"] == "user":
                            role = MessagesRole.USER
                        else:
                            role = MessagesRole.ASSISTANT

                        messages.append(Messages(role=role, content=content))

                # 3. Текущий вопрос пользователя
                u_role = MessagesRole.USER
                cur_msg = Messages(role=u_role, content=user_message)
                messages.append(cur_msg)

                # 4. Запрос к модели
                chat_request = Chat(
                    messages=messages, model=model_name, temperature=0.7
                )

                response = giga.chat(chat_request)

                # 5. Проверяем, что ответ не пустой
                answer = response.choices[0].message.content
                if answer and answer.strip():
                    return answer.strip()
                else:
                    return "Ошибка: Пустой ответ от модели."

        except Exception as e:
            if attempt == 2:
                return f"Ошибка API: {e}"
            time.sleep(2)
