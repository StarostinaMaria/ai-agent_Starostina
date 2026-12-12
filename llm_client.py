import os
import time
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole
from dotenv import load_dotenv

load_dotenv()


def ask_llm(history, system_prompt):
    """Отправляет историю сообщений в GigaChat."""
    api_key = os.getenv("GIGACHAT_KEY")

    if not api_key:
        return "Ошибка: не задан GIGACHAT_KEY"

    for attempt in range(3):
        try:
            with GigaChat(
                credentials=api_key, verify_ssl_certs=False, timeout=60
            ) as giga:

                sys_role = MessagesRole.SYSTEM
                sys_msg = Messages(role=sys_role, content=system_prompt)
                messages = [sys_msg]

                for msg in history:
                    content = msg.get("content", "").strip()
                    if content:
                        if msg["role"] == "user":
                            role = MessagesRole.USER
                        else:
                            role = MessagesRole.ASSISTANT

                        messages.append(Messages(role=role, content=content))

                # Выносим длинное имя модели в переменную
                m_name = "GigaChat-3-Ultra"

                chat_request = Chat(messages=messages, model=m_name, temperature=0.7)

                response = giga.chat(chat_request)

                answer = response.choices[0].message.content
                if answer:
                    return answer
                else:
                    return "Ошибка: Пустой ответ."

        except Exception as e:
            if attempt == 2:
                return f"Ошибка API: {e}"
            time.sleep(2)
