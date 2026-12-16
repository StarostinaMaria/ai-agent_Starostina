# Файл для общения с пользователем
import agent
import api_client
import llm_client


def print_help():
    """Выводит справку по командам и их назначению."""
    print("СПРАВКА ПО КОМАНДАМ")
    print("add <название>  — Добавить тренировку (пример: add Жим лежа)")
    print("list            — Показать список всех тренировок")
    print("done <id>       — Отметить тренировку выполненной (пример: done 1)")
    print("help            — Показать эту справку")
    print("chat            — Войти в режим чата с ИИ")
    print("exit            — Завершить работу программы")
    print("motivation      — Получить мотивационную цитату")


def main():
    print("Привет! Я помощник по тренировкам.")

    # Загружаем данные при старте
    workouts = agent.load_workouts()

    while True:
        user_input = input("\nВведите команду > ").strip()

        if not user_input:
            continue

        parts = user_input.split(" ", 1)
        command = parts[0].lower()

        if command == "exit":
            if len(parts) > 1:
                print("Ошибка: Команда exit не принимает аргументов.")
            else:
                if agent.save_workouts(workouts):
                    print("Данные сохранены. До свидания!")
                    break  # Выход только при успехе
                else:
                    print("Ошибка сохранения! Попробуйте еще раз.")

        elif command == "help":
            print_help()

        elif command == "add":
            if len(parts) > 1:
                print(agent.add_workout(workouts, parts[1]))
            else:
                print("Ошибка: Напишите название. Пример: add Приседания")

        elif command == "list":
            print(agent.show_workouts(workouts))

        elif command == "done":
            if len(parts) > 1:
                try:
                    w_id = int(parts[1])
                    print(agent.mark_done(workouts, w_id))
                except ValueError:
                    print("Ошибка: ID должен быть числом! Пример: done 1")
            else:
                print("Ошибка: Напишите ID. Пример: done 1")
        elif command == "motivation":
            if len(parts) > 1:
                print("Ошибка: Команда motivation не принимает аргументов.")
            else:
                print(api_client.get_motivation())
        elif command == "chat":
            if len(parts) > 1:
                print("Ошибка: chat не принимает аргументов.")
            else:
                print("Чат запущен.")
                sys_prompt = (
                    "Ты — опытный фитнес-тренер. "
                    "Отвечай кратко и по делу. "
                    "Давай безопасные советы по тренировкам."
                )
                chat_history = []

                while True:
                    try:
                        user_msg = input("Вы: ").strip()
                        if not user_msg:
                            continue

                        if user_msg == "/exit":
                            print("Выход из чата.")
                            break
                        elif user_msg == "/clear":
                            chat_history.clear()
                            print("История чата очищена.")
                            continue

                        print("Агент думает...")
                        hist = chat_history
                        prompt = sys_prompt
                        answer = llm_client.ask_llm(hist, user_msg, prompt)
                        print(f"Агент: {answer}")

                        if not answer.startswith("Ошибка"):
                            u_msg = {"role": "user", "content": user_msg}
                            a_msg = {"role": "assistant", "content": answer}
                            chat_history.append(u_msg)
                            chat_history.append(a_msg)

                    except KeyboardInterrupt:
                        print("\nВыход из чата.")
                        break

        else:
            print("Неизвестная команда. Напишите help.")


if __name__ == "__main__":
    main()
