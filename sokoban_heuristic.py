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
def linker(map, src, dest, weight):
    """
    Adds a forward and reverse edge with fixed capacity=1 as each square can only hold 1 crate
    """
    crate_capacity = 1
    map[src].append([dest, crate_capacity, weight, len(map[dest])])
    map[dest].append([src, crate_capacity -1, -weight, len(map[src]) - 1])



def construct_map_graph(cost_matrix: List[List[float]]):
    """
    Build a directed graph where crates are matched to goals,each crate is connected to
    every goal with its cost
    """
    numof_crates = len(cost_matrix)
    numof_goals = len(cost_matrix[0])
    start = 0
    end = numof_crates + numof_goals + 1
    map_graph = [[] for _ in range(end + 1)]

    # Connect source to each crate node
    for c in range(numof_crates):
        linker(map_graph, start, 1 + c, 0)
        # Connect crates to all goals nodes
        for g in range(numof_goals):
            linker(map_graph, 1 + c, 1 + numof_crates + g, cost_matrix[c][g])

    # Connect goals to the end
    for g in range(numof_goals):
        linker(map_graph, 1 + numof_crates + g, end, 0)

    return map_graph, start, end


def min_cost(cost_matrix: List[List[float]]) -> float:
    map_graph, start, end = construct_map_graph(cost_matrix)
    crate_count = len(cost_matrix)
    total_cost = 0
    flow = 0

    while flow < crate_count:
        # Initialize shortest-path arrays
        # very big number as we want min distance
        dist = [10**9] * (end + 1)
        # node and edge of parent node
        parent = [(-1, -1)] * (end + 1)
        # is this node in queue?
        in_queue = [False] * (end + 1)
        # dsitance to the start node is zero
        dist[start] = 0

        nodes_queue = collections.deque([start])
        in_queue[start] = True

        while nodes_queue:
            current_node = nodes_queue.popleft()
            in_queue[current_node] = False

            for index, (temp, cap, weight, _) in enumerate(map_graph[current_node]):
                if cap and dist[temp] > dist[current_node] + weight:
                    dist[temp] = dist[current_node] + weight
                    parent[temp] = (current_node, index)
                    if not in_queue[temp]:
                        nodes_queue.append(temp)
                        in_queue[temp] = True

        if dist[end] == 10**9:
            break

        flow += 1
        total_cost += dist[end]
        node = end

        while node != start:
            prev, edge_idx = parent[node]
            rev_idx = map_graph[prev][edge_idx][3]
            map_graph[prev][edge_idx][1] -= 1
            map_graph[node][rev_idx][1] += 1
            node = prev

    return total_cost


def precompute_goal_distances(problem: SokobanProblem):
    walkable_positions = problem.layout.walkable
    Un_reachable = problem.layout.width * problem.layout.height + 1
    all_distances = {}

    for goal in problem.layout.goals:
        dist_grid = [[Un_reachable] * problem.layout.height for _ in range(problem.layout.width)]
        dist_grid[goal.x][goal.y] = 0
        q = collections.deque([goal])

        while q:
            curr = q.popleft()
            for direction in Direction:
                nxt = curr + direction.to_vector()
                if nxt in walkable_positions and dist_grid[nxt.x][nxt.y] == Un_reachable:
                    ahead = nxt + direction.to_vector()
                    if ahead in walkable_positions:
                        dist_grid[nxt.x][nxt.y] = dist_grid[curr.x][curr.y] + 1
                        q.append(nxt)
        all_distances[goal] = dist_grid

    problem.cache()['goal_distances'] = all_distances



def strong_heuristic(problem: SokobanProblem, state: SokobanState) -> float:
    #TODO: ADD YOUR CODE HERE
    #IMPORTANT: DO NOT USE "problem.get_actions" HERE.
    # Calling it here will mess up the tracking of the expanded nodes count
    # which is the number of get_actions calls during the search
    #NOTE: you can use problem.cache() to get a dictionary in which you can store information that will persist between calls of this function
    # This could be useful if you want to store the results heavy computations that can be cached and used across multiple calls of this function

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

    heuristic_value = min_cost(cost_matrix)
    cache['memoized_costs'][key] = heuristic_value
    return heuristic_value