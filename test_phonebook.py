import pytest
from pytest_mock import MockerFixture
from pathlib import Path
from phonebook import (
    add_contact,
    search_name,
    search_number,
    search_general,
    edit_contact,
    delete_contact,
    load_phonebook,
    save_phonebook,
    file_path
)


@pytest.fixture(autouse=True, scope="function")
def clean_phonebook_file():
    """Очищает файл перед каждым тестом"""
    if file_path.exists():
        file_path.unlink()
    file_path.write_text('{"contacts": []}', encoding='utf-8')
    yield


def test_load_phonebook_file_exists_valid_json(mocker: MockerFixture):
    mock_file_content = '{"contacts": [{"id": 1, "name": "Иван", "number": "123", "comment": "Рабочий"}]}'
    mock_open_func = mocker.mock_open(read_data=mock_file_content)
    mocker.patch('builtins.open', mock_open_func)
    mocker.patch.object(Path, 'exists', return_value=True)

    result = load_phonebook()

    assert result == {"contacts": [{"id": 1, "name": "Иван", "number": "123", "comment": "Рабочий"}]}


def test_load_phonebook_file_not_exists(mocker: MockerFixture):
    mocker.patch.object(Path, 'exists', return_value=False)
    mock_open_write = mocker.mock_open()
    mocker.patch('builtins.open', mock_open_write)
    mock_json_dump = mocker.patch('json.dump')
    mock_json_load = mocker.patch('json.load', return_value={"contacts": []})

    result = load_phonebook()

    assert result == {"contacts": []}
    mock_json_dump.assert_called_once()
    mock_json_load.assert_called_once()


def test_save_phonebook(mocker: MockerFixture):
    phonebook = {"contacts": [{"id": 1, "name": "Иван", "number": "123", "comment": "Рабочий"}]}
    mock_open_func = mocker.mock_open()
    mock_json_dump = mocker.patch('json.dump')
    mocker.patch('builtins.open', mock_open_func)

    save_phonebook(phonebook)

    mock_json_dump.assert_called_once_with(
        phonebook,
        mocker.ANY,
        ensure_ascii=False,
        indent=4
    )


def test_add_contact(mocker: MockerFixture):
    phonebook = {"contacts": []}
    mocker.patch('builtins.input', side_effect=['Иван', '123-456', 'Рабочий'])
    mock_save = mocker.patch('phonebook.save_phonebook')

    add_contact(phonebook)

    assert len(phonebook["contacts"]) == 1
    contact = phonebook["contacts"][0]
    assert contact["name"] == "Иван"
    assert contact["number"] == 123456
    assert contact["comment"] == "Рабочий"
    mock_save.assert_called_once_with(phonebook)


def test_search_name(mocker: MockerFixture):
    phonebook = {
        "contacts": [
            {"id": 1, "name": "Иван Иванов", "number": "123", "comment": "Друг"},
            {"id": 2, "name": "Пётр Петров", "number": "456", "comment": "Коллега"}
        ]
    }
    mocker.patch('builtins.input', return_value='Иван')

    result = search_name(phonebook)

    assert len(result) == 1
    assert result[0]["name"] == "Иван Иванов"


def test_search_number(mocker: MockerFixture):
    phonebook = {
        "contacts": [
            {"id": 1, "name": "Иван Иванов", "number": 123, "comment": "Друг"},
            {"id": 2, "name": "Пётр Петров", "number": 456, "comment": "Коллега"}
        ]
    }
    mocker.patch('builtins.input', return_value='456')

    result = search_number(phonebook)

    assert len(result) == 1
    assert result[0]["name"] == "Пётр Петров"


def test_search_general(mocker: MockerFixture):
    phonebook = {
        "contacts": [
            {"id": 1, "name": "Иван Иванов", "number": 123, "comment": "Друг из Москвы"},
            {"id": 2, "name": "Анна Сидорова", "number": 789, "comment": "Коллега из Питера"}
        ]
    }

    mocker.patch('builtins.input', return_value='Иванов')

    result = search_general(phonebook)

    assert result[0]["id"] == 1
    assert "Иванов" in result[0]["name"]


def test_edit_contact(mocker: MockerFixture):
    phonebook = {
        "contacts": [
            {"id": 1, "name": "Иван Иванов", "number": 123, "comment": "Старый комментарий"}
        ]
    }

    mocker.patch('phonebook.find_contact', return_value=[
        {"id": 1, "name": "Иван Иванов", "number": 123, "comment": "Старый комментарий"}
    ])

    mocker.patch('builtins.input', side_effect=['Новый комментарий'])
    mock_save = mocker.patch('phonebook.save_phonebook')
    mocker.patch('phonebook.select_data_edit', return_value=3)

    edit_contact(phonebook)

    assert phonebook["contacts"][0]["comment"] == "Новый комментарий"
    mock_save.assert_called_once_with(phonebook)


def test_delete_contact(mocker: MockerFixture):
    phonebook = {
        "contacts": [
            {"id": 1, "name": "Иван Иванов", "number": 123, "comment": "Комментарий"}
        ]
    }
    mocker.patch('phonebook.find_contact', return_value=[
        {"id": 1, "name": "Иван Иванов", "number": 123, "comment": "Комментарий"}
    ])
    mocker.patch('builtins.input', return_value='1')
    mock_save = mocker.patch('phonebook.save_phonebook')

    delete_contact(phonebook)

    assert len(phonebook["contacts"]) == 0
    mock_save.assert_called_once_with(phonebook)
