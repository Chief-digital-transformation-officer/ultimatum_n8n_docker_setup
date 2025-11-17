"""Interactive prompts for user input"""

import questionary
from questionary import Style

# Кастомный стиль для prompts
custom_style = Style([
    ('qmark', 'fg:#673ab7 bold'),
    ('question', 'bold'),
    ('answer', 'fg:#f44336 bold'),
    ('pointer', 'fg:#673ab7 bold'),
    ('highlighted', 'fg:#673ab7 bold'),
    ('selected', 'fg:#cc5454'),
    ('separator', 'fg:#cc5454'),
    ('instruction', ''),
    ('text', ''),
])


def ask_text(question: str, default: str = "") -> str:
    """Текстовый ввод"""
    return questionary.text(question, default=default, style=custom_style).ask() or default


def ask_password(question: str) -> str:
    """Ввод пароля"""
    return questionary.password(question, style=custom_style).ask() or ""


def ask_confirm(question: str, default: bool = False) -> bool:
    """Подтверждение да/нет"""
    return questionary.confirm(question, default=default, style=custom_style).ask()


def ask_select(question: str, choices: list) -> str:
    """Выбор из списка"""
    return questionary.select(question, choices=choices, style=custom_style).ask()


def ask_checkbox(question: str, choices: list) -> list:
    """Множественный выбор"""
    return questionary.checkbox(question, choices=choices, style=custom_style).ask()


def ask_number(question: str, default: int = 1) -> int:
    """Ввод числа"""
    result = questionary.text(
        question, 
        default=str(default),
        validate=lambda text: text.isdigit() or "Введите число",
        style=custom_style
    ).ask()
    
    return int(result) if result else default

