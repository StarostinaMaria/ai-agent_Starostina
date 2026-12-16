import unittest
import os
import agent
from unittest.mock import patch, Mock, MagicMock
import api_client
import llm_client
from gigachat.models import MessagesRole


class TestAgent(unittest.TestCase):

    def setUp(self):
        # Подменяем имя файла на тестовое, чтобы не испортить основные данные
        self.test_file = "test_workouts.json"
        agent.DATA_FILE = self.test_file
        self.workouts = []

    def tearDown(self):
        # Удаляем тестовый файл после каждого теста
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_add_workout(self):
        """Проверяем добавление тренировки."""
        result = agent.add_workout(self.workouts, "Приседания")
        self.assertEqual(result, "Добавлено: Приседания")
        self.assertEqual(len(self.workouts), 1)
        # Проверяем, что статус "В планах"
        self.assertFalse(self.workouts[0]["done"])

    def test_mark_done(self):
        """Проверяем изменение состояния (отметку о выполнении)."""
        agent.add_workout(self.workouts, "Жим")
        result = agent.mark_done(self.workouts, 1)
        self.assertEqual(result, "Тренировка 'Жим' выполнена!")
        # Проверяем, что статус изменился
        self.assertTrue(self.workouts[0]["done"])

    def test_mark_done_error(self):
        """Проверяем ошибку при неверном ID."""
        result = agent.mark_done(self.workouts, 99)
        self.assertEqual(result, "Ошибка: Такого ID нет.")

    def test_save_and_load(self):
        """Проверяем, что данные сохраняются в файл и загружаются обратно."""
        agent.add_workout(self.workouts, "Бег")
        agent.save_workouts(self.workouts)

        loaded = agent.load_workouts()
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["title"], "Бег")

    def test_load_no_file(self):
        """Проверяем первый запуск (когда файла еще нет)."""
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
        loaded = agent.load_workouts()
        # Должен вернуться пустой список
        self.assertEqual(loaded, [])

    def test_show_workouts(self):
        """Проверяем вывод списка."""
        self.assertEqual(agent.show_workouts(self.workouts), "Список пуст.")
        agent.add_workout(self.workouts, "Йога")
        result = agent.show_workouts(self.workouts)
        self.assertIn("Йога", result)

    @patch("api_client.requests.get")
    def test_motivation_success(self, mock_get):
        """Тест успешного получения цитаты."""
        mock_response = Mock()
        mock_response.status_code = 200
        # Имитируем ответ от ZenQuotes (это список со словарем)
        mock_response.json.return_value = [{"q": "Текст цитаты", "a": "Автор"}]
        mock_get.return_value = mock_response

        result = api_client.get_motivation()
        self.assertIn("Цитата:", result)
        self.assertIn("Текст цитаты", result)
        self.assertIn("Автор", result)

    @patch("api_client.requests.get")
    def test_motivation_timeout(self, mock_get):
        """Тест таймаута."""
        import requests

        mock_get.side_effect = requests.exceptions.Timeout()
        result = api_client.get_motivation()
        self.assertEqual(result, "Ошибка: Превышено время ожидания.")

    @patch("api_client.requests.get")
    def test_motivation_bad_status(self, mock_get):
        """Тест ошибочного HTTP-статуса."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_get.return_value = mock_response
        result = api_client.get_motivation()
        self.assertEqual(result, "Ошибка: Сервер вернул статус 500.")

    @patch("api_client.requests.get")
    def test_motivation_broken_json(self, mock_get):
        """Тест некорректного JSON."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = mock_response
        result = api_client.get_motivation()
        expected = "Ошибка: Некорректный ответ от API (не JSON)."
        self.assertEqual(result, expected)

    @patch("llm_client.GigaChat")
    def test_ask_llm_success(self, mock_gigachat):
        """Тест успешного ответа и состава сообщений."""
        env = {"GIGACHAT_KEY": "test_key", "GIGACHAT_MODEL": "ChosenModel"}
        with patch.dict(os.environ, env):
            mock_client = MagicMock()
            mock_response = MagicMock()
            mock_response.choices[0].message.content = "Пей больше воды!"
            mock_client.chat.return_value = mock_response
            mock_gigachat.return_value.__enter__.return_value = mock_client

            history = []
            q = "Как качать пресс?"
            prompt = "Ты тренер"
            result = llm_client.ask_llm(history, q, prompt)
            self.assertEqual(result, "Пей больше воды!")

            sent = mock_client.chat.call_args[0][0]
            self.assertEqual(sent.model, "ChosenModel")
            self.assertEqual(len(sent.messages), 2)
            self.assertEqual(sent.messages[0].role, MessagesRole.SYSTEM)
            self.assertEqual(sent.messages[1].content, "Как качать пресс?")

    @patch("llm_client.GigaChat")
    def test_ask_llm_history_and_empty(self, mock_gigachat):
        """Проверка истории и ответа из пробелов."""
        env = {"GIGACHAT_KEY": "test_key"}
        with patch.dict(os.environ, env):
            mock_client = MagicMock()
            mock_gigachat.return_value.__enter__.return_value = mock_client

            history = [
                {"role": "user", "content": "A"},
                {"role": "assistant", "content": "OK"},
            ]

            mock_response = MagicMock()
            mock_response.choices[0].message.content = "   "
            mock_client.chat.return_value = mock_response

            result = llm_client.ask_llm(history, "B", "Ты тренер")
            self.assertIn("Пустой ответ", result)

            sent = mock_client.chat.call_args[0][0]
            self.assertEqual(len(sent.messages), 4)
            self.assertEqual(sent.messages[1].content, "A")
            self.assertEqual(sent.messages[2].content, "OK")
            self.assertEqual(sent.messages[3].content, "B")


if __name__ == "__main__":
    unittest.main()
