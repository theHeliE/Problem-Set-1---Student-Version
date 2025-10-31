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
    '''
    Breadth-First Search (BFS) algorithm 


    First we check if the initial state is the goal state. If it is, we return an empty list of actions since no moves are needed.
    We initialize a queue (frontier) to keep track of states to explore, starting with the initial state and an empty action list.
    We also maintain a set (explored) to keep track of states that have already been explored to avoid revisiting them. (Graph search)
    We loop until there are no more states in the frontier:
        We dequeue the first state and its associated action path from the frontier.
        For each possible action from the current state:
            We generate the successor state by applying the action.
            We check if this successor state is the goal state. If it is, we return the current action path plus the new action.
            If the successor state has not been explored yet, we add it to the explored set and enqueue it in the frontier along with the updated action path.
            If no solution is found after exploring all states, we return None.
    '''
    if problem.is_goal(initial_state):
        return []  # No actions needed, empty path
    
    frontier = deque()
    frontier.append((initial_state, []))
    explored = set()
    explored.add(initial_state)
    
    while frontier:
        state, path = frontier.popleft()
        for action in problem.get_actions(state):
            successor = problem.get_successor(state, action)

            # Test goal and terminate if found
            if problem.is_goal(successor):
                return path + [action]
            
            #check if the state has been explored
            if successor not in explored:
                explored.add(successor)
                frontier.append((successor, path + [action]))
    #no solution found            
    return None

def DepthFirstSearch(problem: Problem[S, A], initial_state: S) -> Solution:
    #TODO: ADD YOUR CODE HERE
    #NotImplemented()

    '''
    Depth-First Search (DFS) algorithm 
    
    Same algothrim as BFS but using a stack (LIFO) instead of a queue (FIFO).

    We initialize a stack (frontier) to keep track of states to explore, starting with the initial state and an empty action list.
    We also maintain a set (explored) to keep track of states that have already been explored to avoid revisiting them. (Graph search)
    We loop until there are no more states in the frontier:
        We pop the first state and its associated action path from the frontier.
        if the current state is the goal state, we return the action path.
        if the current state has not been explored yet, we add it to the explored set.
            For each possible action from the current state:
                We generate the successor state by applying the action.
                We push the successor state onto the stack along with the updated action path.
    If no solution is found after exploring all states, we return None.
    '''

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
    '''
    UniformCostSearch (UCS) algorithm 

    We initialize a priority queue (frontier) to keep track of states to explore, starting with the cost, a counter for the sequence, the initial state and an empty action list.
    We also maintain a set (explored) to keep track of states that have already been explored to avoid revisiting them. (Graph search)
    We loop until there are no more states in the frontier:
        We dequeue the first state and its cost and action path from the frontier.
        if the current state is the goal state, we return the action path.
        if the current state has not been explored yet, we add it to the explored set.
            For each possible action from the current state:
                We generate the successor state by applying the action.
                We calculate the new cost by adding the action cost to the current cost.
                We push the successor state onto the priority queue along with the new cost, updated action path
    If no solution is found after exploring all states, we return None.
    '''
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
    '''
    AStarSearch (ACS) algorithm 

    We initialize a priority queue (frontier) to keep track of states to explore, starting with the f_cost (cost + heuristic), a counter for the sequence, the initial state and an empty action list.
    We also maintain a set (explored) to keep track of states that have already been explored to avoid revisiting them. (Graph search)
    We loop until there are no more states in the frontier:
        We dequeue the first state and its f_cost and action path from the frontier.
        We calculate the g_cost by subtracting the heuristic value from the f_cost.
        if the current state is the goal state, we return the action path.
        if the current state has not been explored yet, we add it to the explored set.
            For each possible action from the current state:
                We generate the successor state by applying the action.
                We calculate the new g_cost by adding the action cost to the current state's path cost.
                We calculate the new f_cost by adding the heuristic value of the successor to the new g_cost.
                We push the successor state onto the priority queue along with the new f_cost, updated action path
    If no solution is found after exploring all states, we return None.
    '''
    frontier = []
    counter = count()  # unique sequence count
    heapq.heappush(frontier, (0, next(counter), initial_state, []))  # (f_cost, count, state, path)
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
    '''
    Greedy Best First Search (GBFS) algorithm 

    We initialize a priority queue (frontier) to keep track of states to explore, starting with the heuristic, a counter for the sequence, the initial state and an empty action list.
    We also maintain a set (explored) to keep track of states that have already been explored to avoid revisiting them. (Graph search)
    We loop until there are no more states in the frontier:
        We dequeue the first state and its heuristic and action path from the frontier.
        if the current state is the goal state, we return the action path.
        if the current state has not been explored yet, we add it to the explored set.
            For each possible action from the current state:
                We generate the successor state by applying the action.
                We push the successor state onto the priority queue along with its heuristic, updated action path
    If no solution is found after exploring all states, we return None.
    '''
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