from sokoban import SokobanProblem, SokobanState
from mathutils import Direction, Point, manhattan_distance
from helpers.utils import NotImplemented

# This heuristic returns the distance between the player and the nearest crate as an estimate for the path cost
# While it is consistent, it does a bad job at estimating the actual cost thus the search will explore a lot of nodes before finding a goal
def weak_heuristic(problem: SokobanProblem, state: SokobanState):
    return min(manhattan_distance(state.player, crate) for crate in state.crates) - 1

#TODO: Import any modules and write any functions you want to use
import collections
from typing import List
def link_nodes(network, src, dest, cap, weight):
    """
    Append a forward and reverse edge to a residual graph.

    Parameters:
        network : list[list]
            Adjacency list of edges in the residual graph.
        src, dest : int
            Source and destination node indices.
        cap : int
            Capacity of the edge.
        weight : float
            Cost of traversing the edge.
    """
    network[src].append([dest, cap, weight, len(network[dest])])
    network[dest].append([src, 0, -weight, len(network[src]) - 1])


def construct_network(cost_table: List[List[float]]):
    """
    Build a directed flow network where crates are matched to goals.
    Each crate is connected to every goal with its corresponding distance cost.

    Returns:
        (graph, source, sink)
    """
    num_crates = len(cost_table)
    num_goals = len(cost_table[0])
    src, sink = 0, num_crates + num_goals + 1
    graph = [[] for _ in range(sink + 1)]

    # Connect source → each crate node
    for c in range(num_crates):
        link_nodes(graph, src, 1 + c, 1, 0)
        # Connect crate → all goals
        for g in range(num_goals):
            link_nodes(graph, 1 + c, 1 + num_crates + g, 1, cost_table[c][g])

    # Connect goals → sink
    for g in range(num_goals):
        link_nodes(graph, 1 + num_crates + g, sink, 1, 0)

    return graph, src, sink


def min_cost_assignment(cost_table: List[List[float]]) -> float:
    """
    Solves the minimum-cost assignment problem using
    the Successive Shortest Path algorithm.
    """
    graph, src, sink = construct_network(cost_table)
    crate_count = len(cost_table)
    total_cost = 0
    flow = 0

    while flow < crate_count:
        # Initialize shortest-path arrays
        dist = [float("inf")] * (sink + 1)
        parent = [(-1, -1)] * (sink + 1)
        in_queue = [False] * (sink + 1)
        dist[src] = 0

        q = collections.deque([src])
        in_queue[src] = True

        # SPFA-style relaxation loop
        while q:
            u = q.popleft()
            in_queue[u] = False

            for idx, (v, cap, weight, _) in enumerate(graph[u]):
                if cap and dist[v] > dist[u] + weight:
                    dist[v] = dist[u] + weight
                    parent[v] = (u, idx)
                    if not in_queue[v]:
                        q.append(v)
                        in_queue[v] = True

        if dist[sink] == float("inf"):
            break  # No augmenting path

        # Push 1 unit of flow along the found path
        flow += 1
        total_cost += dist[sink]
        node = sink

        while node != src:
            prev, edge_idx = parent[node]
            rev_idx = graph[prev][edge_idx][3]
            graph[prev][edge_idx][1] -= 1
            graph[node][rev_idx][1] += 1
            node = prev

    return total_cost


# ---------------------------------------------------------------------------
# Distance caching utilities
# ---------------------------------------------------------------------------

def precompute_goal_distances(problem: SokobanProblem):
    """
    Performs BFS from each goal to determine reachability costs to all tiles.
    Saves results into the problem cache for reuse.
    """
    walkable = problem.layout.walkable
    INF = problem.layout.width * problem.layout.height + 1
    all_distances = {}

    for goal in problem.layout.goals:
        dist_grid = [[INF] * problem.layout.height for _ in range(problem.layout.width)]
        dist_grid[goal.x][goal.y] = 0
        q = collections.deque([goal])

        while q:
            curr = q.popleft()
            for direction in Direction:
                nxt = curr + direction.to_vector()
                if nxt in walkable and dist_grid[nxt.x][nxt.y] == INF:
                    ahead = nxt + direction.to_vector()
                    if ahead in walkable:
                        dist_grid[nxt.x][nxt.y] = dist_grid[curr.x][curr.y] + 1
                        q.append(nxt)
        all_distances[goal] = dist_grid

    problem.cache()['goal_distances'] = all_distances


# ---------------------------------------------------------------------------
# Strong heuristic implementation
# ---------------------------------------------------------------------------

def strong_heuristic(problem: SokobanProblem, state: SokobanState) -> float:
    #TODO: ADD YOUR CODE HERE
    #IMPORTANT: DO NOT USE "problem.get_actions" HERE.
    # Calling it here will mess up the tracking of the expanded nodes count
    # which is the number of get_actions calls during the search
    #NOTE: you can use problem.cache() to get a dictionary in which you can store information that will persist between calls of this function
    # This could be useful if you want to store the results heavy computations that can be cached and used across multiple calls of this function
    """
    A strong admissible heuristic for Sokoban based on optimal crate-to-goal matching.
    It computes a minimum-cost assignment between crates and goals
    using cached distance information and min-cost flow.
    """
    cache = problem.cache()

    if 'goal_distances' not in cache:
        precompute_goal_distances(problem)
        cache['memoized_costs'] = {}

    crate_positions = tuple(sorted(state.crates, key=lambda c: (c.x, c.y)))
    key = hash(crate_positions)

    if key in cache['memoized_costs']:
        return cache['memoized_costs'][key]

    dist_cache = cache['goal_distances']
    cost_matrix = [
        [dist_cache[goal][crate.x][crate.y] for goal in problem.layout.goals]
        for crate in state.crates
    ]

    heuristic_value = min_cost_assignment(cost_matrix)
    cache['memoized_costs'][key] = heuristic_value
    return heuristic_value