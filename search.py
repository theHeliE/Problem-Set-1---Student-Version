import queue
from problem import HeuristicFunction, Problem, S, A, Solution
from collections import deque
from helpers.utils import NotImplemented
from itertools import count

#TODO: Import any modules you want to use
import heapq

# All search functions take a problem and a state
# If it is an informed search function, it will also receive a heuristic function
# S and A are used for generic typing where S represents the state type and A represents the action type

# All the search functions should return one of two possible type:
# 1. A list of actions which represent the path from the initial state to the final state
# 2. None if there is no solution

def BreadthFirstSearch(problem: Problem[S, A], initial_state: S) -> Solution:
    #TODO: ADD YOUR CODE HERE
    #NotImplemented()
    if problem.is_goal(initial_state):
        return []  # No actions needed, empty path
    
    frontier = deque()
    frontier.append((initial_state, []))
    explored = set()
    explored.add(initial_state)
    
    while frontier:
        state, path = frontier.popleft()
        for action in problem.get_actions(state):
            child_state = problem.get_successor(state, action)

            # Test goal and terminate if found
            if problem.is_goal(child_state):
                return path + [action]
            
            #check if the state has been explored
            if child_state not in explored:
                explored.add(child_state)
                frontier.append((child_state, path + [action]))
    #no solution found            
    return None

def DepthFirstSearch(problem: Problem[S, A], initial_state: S) -> Solution:
    #TODO: ADD YOUR CODE HERE
    #NotImplemented()
    frontier = [(initial_state, [])]  # same algo but use stack and check goal after pop, no initial goal test bc we get the deepest solution
    explored_set = set()
    while frontier:
        state, path = frontier.pop()
        if problem.is_goal(state):
            return path
        if state not in explored_set:
            explored_set.add(state)
            
            # expand node
            for action in problem.get_actions(state):
                successor = problem.get_successor(state, action)
                frontier.append((successor, path + [action]))
    return None
    

def UniformCostSearch(problem: Problem[S, A], initial_state: S) -> Solution:
    #TODO: ADD YOUR CODE HERE
    #NotImplemented()
    frontier = []
    counter = count()  # unique sequence count
    heapq.heappush(frontier, (0, next(counter), initial_state, []))  # (cost, count, state, path)
    explored_set = set()
    while frontier:
        cost, _, state, path = heapq.heappop(frontier)
        if problem.is_goal(state):
            return path
        if state not in explored_set:
            explored_set.add(state)
            for action in problem.get_actions(state):
                successor = problem.get_successor(state, action)
                action_cost = problem.get_cost(state, action)
                heapq.heappush(frontier, (cost + action_cost, next(counter), successor, path + [action]))
    return None

def AStarSearch(problem: Problem[S, A], initial_state: S, heuristic: HeuristicFunction) -> Solution:
    #TODO: ADD YOUR CODE HERE
    #NotImplemented()
    frontier = []
    counter = count()  # unique sequence count
    heapq.heappush(frontier, (0, next(counter), initial_state, []))  # (cost, count, state, path)
    explored_set = set()
    while frontier:
        f_cost, _, state, path = heapq.heappop(frontier)
        g_cost = f_cost - heuristic(problem, state)

        if problem.is_goal(state):
            return path
        if state not in explored_set:
            explored_set.add(state)
            for action in problem.get_actions(state):
                successor = problem.get_successor(state, action)
                action_cost = problem.get_cost(state, action)
                new_g_cost = g_cost + action_cost
                new_f_cost = new_g_cost + heuristic(problem, successor)
                heapq.heappush(frontier, (new_f_cost, next(counter), successor, path + [action]))
    return None

def BestFirstSearch(problem: Problem[S, A], initial_state: S, heuristic: HeuristicFunction) -> Solution:
    #TODO: ADD YOUR CODE HERE
    #NotImplemented()
    frontier = []
    counter = count()  # unique sequence count
    heapq.heappush(frontier, (heuristic(problem, initial_state), next(counter), initial_state, []))  # (heuristic, count, state, path)
    explored_set = set()
    while frontier:
        h, _, state, path = heapq.heappop(frontier)

        if problem.is_goal(state):
            return path
        if state not in explored_set:
            explored_set.add(state)
            for action in problem.get_actions(state):
                successor = problem.get_successor(state, action)
                heapq.heappush(frontier, (heuristic(problem, successor), next(counter), successor, path + [action]))
    return None