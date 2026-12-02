import requests


def get_motivation():
    """Получает случайную мотивационную цитату (ZenQuotes)."""
    url = "https://zenquotes.io/api/random"

    try:
        # timeout=5 (таймаут), verify=True (проверка TLS)
        response = requests.get(url, timeout=5, verify=True)

        # Проверка HTTP-статуса
        if response.status_code != 200:
            return f"Ошибка: Сервер вернул статус {response.status_code}."

        # Разбор JSON
        try:
            data = response.json()[0]  # ZenQuotes возвращает список
            quote = data["q"]
            author = data["a"]
        except (ValueError, KeyError, IndexError):
            return "Ошибка: Некорректный ответ от API."

        return f"Цитата: '{quote}' — {author}"

    except requests.exceptions.Timeout:
        return "Ошибка: Превышено время ожидания."
    except requests.exceptions.RequestException:
        return "Ошибка сети. Проверьте интернет."
