import json
import re
from pathlib import Path
from json.decoder import JSONDecodeError

"""Путь к файлу данных"""
file_path = Path('phonebook.json')


def load_phonebook():
    """Загрузка справочника из файла."""
    data = ''

    if file_path.exists():
        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)
        except JSONDecodeError:
            print("Недопустимый формат JSON!")
    else:
        data_json = {"contacts": []}

        with open(file_path, 'w', encoding="utf-8") as file:
            json.dump(data_json, file, indent=4, ensure_ascii=False)

        with open(file_path, 'r', encoding="utf-8") as file:
            data = json.load(file)

    return data


def clear_number(number):
    """Оставляем в номере только цифры."""
    return re.sub(r'\D','',number)


def data_validation(data,type):
    """Валидация введённых данных."""
    if type == 'name':
        if not data:
            print('Имя не может быть пустым!')
            return


    if type == 'number':
        if not data:
            print('Номер не может быть пустым!')
            return

        if clear_number(data) == '':
            print('\nНомер должен содержать цифры!')
            return

    return 'ok'


def print_contact(contact_list):
    """Вывод списка найденных контактов."""
    if not contact_list:
        print("\nКонтакт не найден.")
        return
    else:
        for row in contact_list:
            print(f"{contact_list.index(row)+1}. {row['name']}: {row['number']} 'Комментрарий:' {row['comment']}")


def contact_list(phonebook, key, data):
    """Создание списка найденных контактов."""
    result = list(row for row in phonebook["contacts"] if data.upper() in str(row[key]).upper())
    return result


def select_data_edit():
    """Выбор данных для редактирования."""
    print("\n=== Список данных для редактирования: ===")
    print("1. Имя")
    print("2. Номер")
    print("3. Комментарий")

    choice = input("Выберите данные для редактирования (1–3): ").strip()

    if clear_number(choice) == '' or int(choice) < 1 or int(choice) > 3:
        print("Неверный выбор. Пожалуйста, введите число от 1 до 3.")
        select_data_edit()
    else:
        return int(choice)


def input_value(parameter):
    """Ввод нового значения для редактирования"""
    value = input("Введите новое значение: ")

    if parameter == 3:
        return value

    if data_validation(value, "name" if parameter == 1 else "number" ) == 'ok':
        return value

    input_value(parameter)


def get_name_key(param):
    """Получение имени ключа"""
    match param:
        case 1:
            return "name"
        case 2:
            return "number"
        case 3:
            return "comment"


def update_contact(phonebook, choice, contact_list):
    """Изменение данных контакта"""
    parameter = select_data_edit()
    new_value = input_value(parameter)
    contact_id = contact_list[choice - 1]["id"]
    key = get_name_key(parameter)

    for index, row in enumerate(phonebook["contacts"]):
        if row.get("id") == contact_id:
            phonebook["contacts"][index][key] = new_value
            save_phonebook(phonebook)
            print(f"Контакт '{row.get('name')}' обновлён.")


def delete_contact_data(phonebook, choice, contact_list):
    """Удаление данных контакта из файла"""
    contact_id = contact_list[choice - 1]["id"]

    phonebook["contacts"] = [row for row in phonebook["contacts"] if row["id"] != contact_id]
    save_phonebook(phonebook)
    print(f"Контакт '{contact_list[choice - 1]["name"]}' удалён.")


def save_phonebook(phonebook):
    """Сохранение справочника в файл."""
    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(phonebook, file, ensure_ascii=False, indent=4)


def show_contacts(phonebook):
    """Отображение всех контактов."""
    if not phonebook or not len(phonebook["contacts"]):
        print("Справочник пуст.")
    else:
        print("\nКонтакты Телефонного справочника:")
        print_contact(phonebook['contacts'])


def add_contact(phonebook):
    """Добавление нового контакта."""
    name = input("Введите имя: ").strip()
    if data_validation(name,'name') != 'ok':
        return

    number = input("Введите номер телефона: ").strip()
    if data_validation(number, 'number') != 'ok':
        return

    cleaned_number = clear_number(number)

    comment = input("Введите комментарий (не обязательно): ").strip()
    if comment == '':
        comment = 'Отсутствует'

    if not len(phonebook["contacts"]):
        id = 1
    else:
        list_id = list()
        for row in phonebook["contacts"]:
            list_id.append(row.get("id"))
            list_id.sort()
            id = list_id[-1]+1

    data = {"id": id, "name": name, "number": int(cleaned_number), "comment": comment}
    phonebook["contacts"].append(data)
    save_phonebook(phonebook)
    print(f"Контакт '{name}' добавлен.")


def search_name(phonebook):
    """Поиск по имени."""
    name = input("Введите имя: ").strip()

    if data_validation(name, 'name') != 'ok':
        print("Не корректное имя.")
        search_name(phonebook)

    return contact_list(phonebook, get_name_key(1), name)


def search_number(phonebook):
    """Поиск по номеру."""
    number = input("Введите номер: ").strip()

    if data_validation(number, 'number') != 'ok':
        print("Не корректный номер.")
        search_number(phonebook)

    return contact_list(phonebook, get_name_key(2), clear_number(number))


def search_comment(phonebook):
    """Поиск по комментарию."""
    comment = input("Введите комментарий: ").strip()

    return contact_list(phonebook, get_name_key(3), comment)


def search_general(phonebook):
    """Общий поиск."""
    string = input("Введите данные поиска: ").strip()

    results = []

    for contact in phonebook["contacts"]:
        if (string.lower() in contact["name"].lower() or
            string.lower() in contact["comment"].lower()):
            results.append(contact)

    return results


def find_contact(phonebook, func_name = None):
    """Поиск контактов."""
    while True:
        print("\n=== Поиск будет производиться по: ===")
        print("1. Имени")
        print("2. Номеру")
        print("3. Комментарию")
        print("4. Общий поиск")
        print("5. Выйти")

        choice = input("Выберите параметр поиска (1–5): ").strip()

        if choice == "1":
            contact_list = search_name(phonebook)
            if func_name == 'edit_contact' or func_name == 'delete_contact':
                return contact_list
            print_contact(contact_list)
        elif choice == "2":
            contact_list = search_number(phonebook)
            if func_name == 'edit_contact' or func_name == 'delete_contact':
                return contact_list
            print_contact(contact_list)
        elif choice == "3":
            contact_list = search_comment(phonebook)
            if func_name == 'edit_contact' or func_name == 'delete_contact':
                return contact_list
            print_contact(contact_list)
        elif choice == "4":
            contact_list = search_general(phonebook)
            if func_name == 'edit_contact' or func_name == 'delete_contact':
                return contact_list
            print_contact(contact_list)
        elif choice == "5":
            return
        else:
            print("Неверный выбор. Пожалуйста, введите число от 1 до 5.")


def edit_contact(phonebook):
    """Редактирование контакта."""
    contact_list = find_contact(phonebook,'edit_contact')
    length_list = len(contact_list)

    if not contact_list:
        print("\nКонтакт не найден.")
        return

    if length_list > 1:
        print_contact(contact_list)
        choice = input(f"Выберите контакт для редактирования (1–{length_list}): ").strip()

        if clear_number(choice) == '' or int(choice) < 1 or  int(choice) > length_list:
            print(f"Неверный выбор. Пожалуйста, введите число от 1 до {length_list}.")
            edit_contact(phonebook)
        else:
            update_contact(phonebook, int(choice),contact_list)
    else:
        update_contact(phonebook, len(contact_list),contact_list)


def delete_contact(phonebook):
    """Удаление контакта."""
    contact_list = find_contact(phonebook, 'delete_contact')
    length_list = len(contact_list)

    if not contact_list:
        print("\nКонтакт не найден.")
        return

    if length_list > 1:
        choice = input(f"Выберите контакт для удаления (1–{length_list}): ").strip()

        if clear_number(choice) == '' or int(choice) < 1 or int(choice) > length_list:
            print_contact(contact_list)
            print(f"Неверный выбор. Пожалуйста, введите число от 1 до {length_list}.")
            delete_contact(phonebook)
        else:
            delete_contact_data(phonebook, int(choice), contact_list)
    else:
        delete_contact_data(phonebook, len(contact_list), contact_list)


def main():
    """Основная функция программы."""
    phonebook = load_phonebook()

    if phonebook:
        print("Телефонный справочник загружен.")

        while True:
            print("\n=== Телефонный справочник ===")
            print("1. Показать все контакты")
            print("2. Добавить контакт")
            print("3. Удалить контакт")
            print("4. Редактировать контакт")
            print("5. Найти контакт")
            print("6. Выйти")

            choice = input("Выберите действие (1–6): ").strip()

            if choice == "1":
                show_contacts(phonebook)
            elif choice == "2":
                add_contact(phonebook)
            elif choice == "3":
                delete_contact(phonebook)
            elif choice == "4":
                edit_contact(phonebook)
            elif choice == "5":
                find_contact(phonebook)
            elif choice == "6":
                print("До свидания!")
                break
            else:
                print("Неверный выбор. Пожалуйста, введите число от 1 до 6.")


if __name__ == "__main__":
    main()