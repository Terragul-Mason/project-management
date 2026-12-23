"""
Фаза 4. Две учебные модели Монте-Карло.
Все исторические недельные значения в этом файле восстановлены для учебного
проекта и не являются фактическими журналами команды.
Запуск: python monte_carlo_phase4.py
Зависимость: numpy
"""
import numpy as np
import csv

SEED = 20261218
N_SIM = 200_000
N_TASKS_PHASE5 = 22

# Восстановленные модельные наблюдения за 12 условных недель
WEEKLY_TASKS = [1, 2, 1, 3, 2, 1, 2, 2, 3, 1, 2, 2]
WEEKLY_HOURS = [27, 31, 29, 35, 33, 25, 36, 31, 35, 33, 29, 36]

# O, M, P — часы. Порядок соответствует задачам P1-P22.
OMP = [
    (8,12,18), (10,16,24), (8,12,18), (3,5,8), (12,18,28),
    (6,10,15), (10,16,24), (10,16,24), (20,30,45), (10,16,24),
    (8,12,18), (10,16,24), (12,18,28), (10,16,24), (10,16,24),
    (12,18,28), (8,12,18), (8,14,22), (8,12,18), (15,24,36),
    (10,16,28), (8,12,18)
]

def summary(name, values):
    return {
        "model": name,
        "mean_weeks": float(np.mean(values)),
        "median_weeks": float(np.median(values)),
        "p80_weeks": float(np.quantile(values, 0.80)),
        "p90_weeks": float(np.quantile(values, 0.90)),
        "p95_weeks": float(np.quantile(values, 0.95)),
    }

def model_1_task_throughput(rng):
    """Каждую неделю выбирается историческое число завершённых задач."""
    samples = rng.choice(WEEKLY_TASKS, size=(N_SIM, 100), replace=True)
    cumulative = np.cumsum(samples, axis=1)
    # Первая неделя, к концу которой накоплено не менее 22 задач
    return (cumulative < N_TASKS_PHASE5).sum(axis=1) + 1

def model_2_hours_and_triangular_omp(rng):
    """Сэмплируются длительности 22 задач и недельная ёмкость команды."""
    triples = np.asarray(OMP, dtype=float)
    task_durations = rng.triangular(
        triples[:, 0], triples[:, 1], triples[:, 2],
        size=(N_SIM, len(triples))
    )
    total_effort = task_durations.sum(axis=1)
    weekly_capacity = rng.choice(WEEKLY_HOURS, size=(N_SIM, 100), replace=True)
    cumulative_capacity = np.cumsum(weekly_capacity, axis=1)
    return (cumulative_capacity < total_effort[:, None]).sum(axis=1) + 1

def main():
    rng = np.random.default_rng(SEED)
    result1 = model_1_task_throughput(rng)
    result2 = model_2_hours_and_triangular_omp(rng)
    summaries = [
        summary("Модель 1: число задач в неделю", result1),
        summary("Модель 2: недельные часы + O/M/P", result2),
    ]
    for row in summaries:
        print(row)
    with open("phase4_monte_carlo_summary.csv", "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=summaries[0].keys())
        writer.writeheader()
        writer.writerows(summaries)

if __name__ == "__main__":
    main()
