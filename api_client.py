import requests


def get_motivation():
    """Получает случайную мотивационную цитату (ZenQuotes)."""
    url = "https://zenquotes.io/api/random"

    try:
        response = requests.get(url, timeout=5, verify=True)

        if response.status_code != 200:
            return f"Ошибка: Сервер вернул статус {response.status_code}."

        try:
            json_data = response.json()

            # Проверка структуры (защита от null и некорректных типов)
            if (
                not isinstance(json_data, list)
                or not json_data
                or not isinstance(json_data[0], dict)
            ):
                return "Ошибка: Некорректная структура ответа."

            data = json_data[0]
            quote = data.get("q")
            author = data.get("a")

            # Проверка значений на пустоту и тип string
            if (
                not isinstance(quote, str)
                or not isinstance(author, str)
                or not quote.strip()
            ):
                return "Ошибка: Некорректные данные в ответе API."

        except ValueError:
            return "Ошибка: Некорректный ответ от API (не JSON)."

        return f"Цитата: '{quote}' — {author}"

    except requests.exceptions.Timeout:
        return "Ошибка: Превышено время ожидания."
    except requests.exceptions.RequestException:
        return "Ошибка сети. Проверьте интернет."
