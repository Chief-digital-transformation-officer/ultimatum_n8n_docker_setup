# 1. код - всегда обернут в класс
# 2. return можно любой объект, который может JSON-сериализоваться
# 3. пример запроса, который будет работать:
# POST /execute/template/return_number
# Host: localhost:8000
# Content-Type: application/json
#
# {}

class TemplateService:
    """Комментарий для сервиса - виден в документации"""

    def return_dict(self):
        """Комментарий метода - виден в документации"""
        return {"key": "value", "number": 42}

    def return_list(self):
        return [1, 2, 3, "text"]

    def return_string(self):
        return "просто строка"

    def return_number(self):
        return 42.5

    def return_bool(self):
        return True

    def return_none(self):
        return None

    def return_complex(self):
        return {
            "data": [1, 2, 3],
            "nested": {"key": "value"},
            "status": "success",
            "count": 100
        }

    def calculate_stats(self, numbers: list):
        return {
            "sum": sum(numbers),
            "average": sum(numbers) / len(numbers),
            "count": len(numbers)
        }

    def filter_data(self, data: list, min_value: int = 0):
        return [x for x in data if x >= min_value]

    def process_text(self, text: str):
        return {
            "length": len(text),
            "words": len(text.split()),
            "uppercase": text.upper()
        }