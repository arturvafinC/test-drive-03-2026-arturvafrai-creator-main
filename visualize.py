import argparse
import importlib.util
from pathlib import Path


def load_solution(solution_file):
    solution_file = Path(solution_file).resolve()
    spec = importlib.util.spec_from_file_location("student_solution_dynamic", solution_file)
    if spec is None or spec.loader is None:
        raise SystemExit(f"Не удалось загрузить решение из {solution_file}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def resolve_dataset(dataset_name):
    base = Path(__file__).resolve().parent / "data"
    candidate = base / dataset_name
    if candidate.exists():
        return candidate
    raise SystemExit(f"Датасет не найден: {candidate}")


def validate_radius_result(result):
    if not isinstance(result, dict):
        raise SystemExit("people_in_network_radius должна вернуть dict")
    for distance, users in result.items():
        if not isinstance(distance, int):
            raise SystemExit("Ключи результата people_in_network_radius должны быть int")
        if not isinstance(users, list) or not all(isinstance(user, str) for user in users):
            raise SystemExit("Значения результата people_in_network_radius должны быть list[str]")


def validate_recommend_result(result):
    if not isinstance(result, list):
        raise SystemExit("recommend_people должна вернуть list")
    for item in result:
        if not isinstance(item, dict):
            raise SystemExit("Каждая рекомендация должна быть словарём")
        if set(item.keys()) != {"user", "distance", "mutual_friends"}:
            raise SystemExit("Каждая рекомендация должна содержать ровно user, distance, mutual_friends")
        if not isinstance(item["user"], str):
            raise SystemExit("Поле user должно быть строкой")
        if not isinstance(item["distance"], int):
            raise SystemExit("Поле distance должно быть int")
        if not isinstance(item["mutual_friends"], int):
            raise SystemExit("Поле mutual_friends должно быть int")


def main():
    parser = argparse.ArgumentParser(description="Visualize homework algorithms")
    parser.add_argument("--mode", choices=["radius", "recommend"], required=True)
    parser.add_argument("--dataset", default="social_small.csv")
    parser.add_argument("--user", required=True)
    parser.add_argument("--max-distance", type=int, default=2)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--solution-file", default=str(Path(__file__).resolve().parent / "student_solution.py"))
    parser.add_argument("--output", help="Path to save image instead of interactive window")
    args = parser.parse_args()

    try:
        import matplotlib.pyplot as plt
        import networkx as nx
    except ImportError as exc:
        raise SystemExit("Для визуализации установите зависимости: pip install networkx matplotlib") from exc

    solution = load_solution(args.solution_file)
    dataset_path = resolve_dataset(args.dataset)
    if not hasattr(solution, "load_graph"):
        raise SystemExit("В решении должна быть функция load_graph")

    graph_data = solution.load_graph(dataset_path)
    graph = nx.Graph()
    for user, neighbors in graph_data.items():
        graph.add_node(user)
        for neighbor in neighbors:
            graph.add_edge(user, neighbor)

    if args.user not in graph:
        raise SystemExit(f"Пользователь {args.user} отсутствует в графе")

    pos = nx.spring_layout(graph, seed=42)
    node_colors = {node: "#8fb9c3" for node in graph.nodes()}
    labels = {node: node for node in graph.nodes()}
    direct_friends = set(graph.neighbors(args.user))
    node_colors[args.user] = "#10243a"
    for friend in direct_friends:
        node_colors[friend] = "#2a9d8f"

    if args.mode == "radius":
        if not hasattr(solution, "people_in_network_radius"):
            raise SystemExit("В решении должна быть функция people_in_network_radius")
        result = solution.people_in_network_radius(args.user, args.max_distance, dataset_path)
        validate_radius_result(result)
        palette = ["#e9c46a", "#f4a261", "#e76f51", "#c1121f"]
        for distance, users in result.items():
            color = palette[min(distance - 1, len(palette) - 1)]
            for user in users:
                if user in node_colors:
                    node_colors[user] = color
                    labels[user] = f"{user}\n(d={distance})"
        title = f"Radius view for {args.user}, max_distance={args.max_distance}"
    else:
        if not hasattr(solution, "recommend_people"):
            raise SystemExit("В решении должна быть функция recommend_people")
        result = solution.recommend_people(args.user, args.max_distance, args.limit, dataset_path)
        validate_recommend_result(result)
        for item in result:
            user = item["user"]
            if user in node_colors:
                node_colors[user] = "#ffb703"
                labels[user] = f"{user}\n(d={item['distance']}, m={item['mutual_friends']})"
        title = f"Recommendations for {args.user}, max_distance={args.max_distance}, limit={args.limit}"

    nx.draw(
        graph,
        pos,
        with_labels=True,
        labels=labels,
        node_color=[node_colors[node] for node in graph.nodes()],
        edge_color="#c7d3d8",
        node_size=900,
        font_size=7,
    )
    plt.title(title)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=150, bbox_inches="tight")
    else:
        plt.show()


if __name__ == "__main__":
    main()
