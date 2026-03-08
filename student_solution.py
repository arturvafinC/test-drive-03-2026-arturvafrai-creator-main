import csv
from collections import deque
from pathlib import Path

DATASET_PATH = Path(__file__).resolve().parent / "data" / "social_small.csv"


def _find_users_file(csv_path):
    csv_path = Path(csv_path)
    if csv_path.name.endswith("_edges.csv"):
        candidate = csv_path.with_name(csv_path.name.replace("_edges.csv", "_users.csv"))
        if candidate.exists():
            return candidate
    candidate = csv_path.with_name(f"{csv_path.stem}_users.csv")
    if candidate.exists():
        return candidate
    return None


def load_graph(csv_path=DATASET_PATH):
    """Прочитать граф из CSV с рёбрами и, при наличии, из companion users-файла."""
    csv_path = Path(csv_path)
    graph = {}

    users_file = _find_users_file(csv_path)
    if users_file is not None:
        with users_file.open(encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:
                    continue
                user = row[0].strip()
                if user:
                    graph.setdefault(user, [])

    with csv_path.open(encoding="utf-8") as f:
        reader = csv.reader(f)
        for left, right in reader:
            left = left.strip()
            right = right.strip()
            if not left or not right:
                continue
            graph.setdefault(left, []).append(right)
            graph.setdefault(right, []).append(left)

    return graph


def people_in_network_radius(user, max_distance, csv_path=DATASET_PATH):
    """Вернуть dict[int, list[str]]: distance -> users на этом расстоянии."""
    graph = load_graph(csv_path)

    if max_distance <= 0 or user not in graph:
        return {}

    visited = {user}
    queue = deque([(user, 0)])
    result = {}

    while queue:
        current, dist = queue.popleft()

        if dist == max_distance:
            continue

        for neighbor in graph.get(current, []):
            if neighbor not in visited:
                visited.add(neighbor)
                new_dist = dist + 1

                if new_dist <= max_distance:
                    result.setdefault(new_dist, []).append(neighbor)
                    queue.append((neighbor, new_dist))

    for d in result:
        result[d].sort()

    return result


def recommend_people(user, max_distance=2, limit=5, csv_path=DATASET_PATH):
    """Вернуть кандидатов для знакомства в фиксированном формате."""
    graph = load_graph(csv_path)

    if user not in graph or limit <= 0 or max_distance < 2:
        return []

    # BFS для расстояний
    visited = {user}
    queue = deque([(user, 0)])
    distances = {user: 0}

    while queue:
        current, dist = queue.popleft()

        if dist == max_distance:
            continue

        for neighbor in graph.get(current, []):
            if neighbor not in visited:
                visited.add(neighbor)
                distances[neighbor] = dist + 1
                queue.append((neighbor, dist + 1))

    direct_friends = set(graph[user])
    user_friends = set(graph[user])

    candidates = []

    for person, dist in distances.items():
        if person == user:
            continue
        if person in direct_friends:
            continue
        if not (2 <= dist <= max_distance):
            continue

        mutual = len(user_friends.intersection(graph.get(person, [])))

        candidates.append({
            "user": person,
            "distance": dist,
            "mutual_friends": mutual
        })

    candidates.sort(
        key=lambda x: (x["distance"], -x["mutual_friends"], x["user"])
    )

    return candidates[:limit]


# Краткое пояснение решения:
# Модель данных:
#
# Структура графа реализована через словарь смежности (adjacency list),
# где ключ - пользователь, а значение - список его друзей.
# Такой формат обеспечивает мгновенный доступ к окружению любого узла.
# Алгоритм для people_in_network_radius:
# Применён поиск в ширину (BFS) с использованием очереди deque.
# Этот метод последовательно исследует граф слой за слоем,
# естественным образом определяя дистанции до всех достижимых вершин.
#
# Почему он подходит:
# BFS математически гарантирует нахождение кратчайшего пути
# до каждой вершины в невзвешенном графе.
# Его временная сложность O(V + E) делает его оптимальным выбором
# для обработки крупных социальных сетей.
#
# Как вы считали рейтинг в recommend_people:
# 1. Запускается BFS для определения расстояния от текущего пользователя до всех остальных.
# 2. Из выборки удаляются сам пользователь и его непосредственные друзья (расстояние 1).
# 3. Для каждого оставшегося кандидата вычисляется количество общих знакомых
# путём нахождения пересечения множеств друзей.
# 4. Финальный список сортируется по приоритетам:
# сначала по возрастанию дистанции, затем по убыванию числа общих друзей,
# и в случае равенства — по возрастанию ID пользователя.