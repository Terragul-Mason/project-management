
import json
from itertools import product
from pathlib import Path


def solve():
    # Файлы находятся в той же папке, что и solver.py
    folder = Path(__file__).resolve().parent
    input_path = folder / "input.json"
    output_path = folder / "result.txt"

    # Читаем исходные данные
    with input_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    participants = data["participants"]
    tasks = data["tasks"]
    capacity = data["capacity_per_person"]
    min_preference = data["min_preference"]

    total_hours = sum(task["hours"] for task in tasks)
    team_capacity = capacity * len(participants)

    # Для каждой задачи определяем участников,
    # которым её разрешено назначить
    eligible_people = []

    for task in tasks:
        eligible = [
            person
            for person in participants
            if task["preferences"][person] >= min_preference
        ]

        if not eligible:
            raise ValueError(
                f'Для задачи {task["id"]} нет подходящих участников '
                f'при минимальном предпочтении {min_preference}.'
            )

        eligible_people.append(eligible)

    best_score = -1
    best_assignment = None
    feasible_count = 0

    # Перебираем все допустимые варианты назначения задач
    for assignment in product(*eligible_people):
        loads = {person: 0 for person in participants}
        scores = {person: 0 for person in participants}

        for task, person in zip(tasks, assignment):
            loads[person] += task["hours"]
            scores[person] += task["preferences"][person]

        # Проверяем ограничения по нагрузке
        if any(load > capacity for load in loads.values()):
            continue

        # Каждый участник должен получить хотя бы одну задачу
        if any(load == 0 for load in loads.values()):
            continue

        feasible_count += 1
        total_score = sum(scores.values())

        if total_score > best_score:
            best_score = total_score
            best_assignment = {
                "assignment": assignment,
                "loads": loads.copy(),
                "scores": scores.copy()
            }

    # Формируем единый текстовый отчёт
    lines = []

    def add(text=""):
        lines.append(str(text))

    add("РЕЗУЛЬТАТЫ РЕШЕНИЯ ЗАДАЧИ РАСПРЕДЕЛЕНИЯ")
    add("=" * 55)
    add(f"Количество участников: {len(participants)}")
    add(f"Количество задач: {len(tasks)}")
    add(f"Минимальное предпочтение: {min_preference}")
    add(f"Максимальная нагрузка на участника: {capacity} ч")
    add(f"Общая трудоёмкость задач: {total_hours} ч")
    add(f"Общая доступная ёмкость команды: {team_capacity} ч")
    add(f"Свободная ёмкость команды: {team_capacity - total_hours} ч")
    add()

    if best_assignment is None:
        add("Допустимое распределение не найдено.")
        add("Необходимо пересмотреть ограничения или исходные данные.")
    else:
        assignment = best_assignment["assignment"]
        loads = best_assignment["loads"]
        scores = best_assignment["scores"]

        add("НАЙДЕННОЕ РАСПРЕДЕЛЕНИЕ")
        add("-" * 55)

        for task, person in zip(tasks, assignment):
            preference = task["preferences"][person]
            add(
                f'{task["id"]} — {task["name"]}: '
                f'{person}, {task["hours"]} ч, '
                f'предпочтение {preference}'
            )

        add()
        add("НАГРУЗКА И ПРЕДПОЧТЕНИЯ УЧАСТНИКОВ")
        add("-" * 55)

        for person in participants:
            add(
                f"{person}: {loads[person]} ч из {capacity} ч; "
                f"сумма предпочтений: {scores[person]}"
            )

        add()
        add(f"Целевая функция Z: {best_score}")
        add(f"Количество допустимых распределений: {feasible_count}")
        add(
            f"Загрузка команды: {total_hours / team_capacity * 100:.2f}%"
        )
        add(f"Свободная ёмкость: {team_capacity - total_hours} ч")

        if feasible_count == 1:
            add("Найденное допустимое распределение является единственным.")
        else:
            add(
                "Найденное распределение имеет максимальную сумму "
                "предпочтений среди допустимых вариантов."
            )

    # Выводим результаты в консоль
    result_text = "\n".join(lines)
    print(result_text)

    # Сохраняем тот же отчёт в текстовый файл
    with output_path.open("w", encoding="utf-8") as file:
        file.write(result_text)
        file.write("\n")

    print(f"\nРезультаты также сохранены в файл: {output_path}")


if __name__ == "__main__":
    solve()
