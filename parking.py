from typing import Any, Dict, Set, Tuple, List
from problem import Problem
from mathutils import Direction, Point
from helpers.utils import NotImplemented

#TODO: (Optional) Instead of Any, you can define a type for the parking state
ParkingState = Any

# An action of the parking problem is a tuple containing an index 'i' and a direction 'd' where car 'i' should move in the direction 'd'.
ParkingAction = Tuple[int, Direction]

# This is the implementation of the parking problem
class ParkingProblem(Problem[ParkingState, ParkingAction]):
    passages: Set[Point]    # A set of points which indicate where a car can be (in other words, every position except walls).
    cars: Tuple[Point]      # A tuple of points where state[i] is the position of car 'i'. 
    slots: Dict[Point, int] # A dictionary which indicate the index of the parking slot (if it is 'i' then it is the lot of car 'i') for every position.
                            # if a position does not contain a parking slot, it will not be in this dictionary.
    width: int              # The width of the parking lot.
    height: int             # The height of the parking lot.

    # This function should return the initial state
    def get_initial_state(self) -> ParkingState:
        #TODO: ADD YOUR CODE HERE
        #NotImplemented()
        """Return the initial parking state.
        
        The initial state is represented as a tuple of Point objects where state[i]
        is the position of car i (A=0, B=1, ...)
        """
        return self.cars
    
    # This function should return True if the given state is a goal. Otherwise, it should return False.
    def is_goal(self, state: ParkingState) -> bool:
        #TODO: ADD YOUR CODE HERE
        #NotImplemented()
        """Check whether every car is parked in its assigned slot.
        
        A state is a goal iff for every car index i:
         1- the position state[i] corresponds to a parking slot (i.e. state[i] is a key in self.slots)
         2- that slot is assigned to car i (i.e. self.slots[state[i]] == i)
        """
        for i in range (len(state)):
            if state[i] not in self.slots:
                return False
            if self.slots[state[i]] != i:
                return False
        return True
    
    # This function returns a list of all the possible actions that can be applied to the given state
    def get_actions(self, state: ParkingState) -> List[ParkingAction]:
        #TODO: ADD YOUR CODE HERE
        #NotImplemented()
        """Generate all valid actions from the given state.
        
        For each car i and each Direction, consider moving car i one step
        in that direction. The action (i, direction) is valid iff:
         1- the destination cell is a passage (not a wall) 
         2- the destination cell is not occupied by any other car
        
        Returns a list of (car_index, Direction) actions.
        """
        actions = []
        occupied = set(state)  # positions currently occupied by cars
        for i in range(len(state)):
            for direction in Direction:
                new_position = state[i] + direction.to_vector()
                # valid if it's a passage and not occupied by another car
                if new_position in self.passages and (new_position not in occupied):
                    actions.append((i, direction))
        return actions

    # This function returns a new state which is the result of applying the given action to the given state
    def get_successor(self, state: ParkingState, action: ParkingAction) -> ParkingState:
        #TODO: ADD YOUR CODE HERE
        #NotImplemented()
        """Return the successor state after applying the action
        
        The successor is produced by moving car i one step in the given direction.
        The returned state is a new tuple with the updated position for car i.
        (No in-place modification of the input state occurs.)
        """

        i, direction = action
        new_position = state[i] + direction.to_vector()
        new_state = list(state)
        new_state[i] = new_position
        return tuple(new_state)
    
    # This function returns the cost of applying the given action to the given state
    def get_cost(self, state: ParkingState, action: ParkingAction) -> float:
        #TODO: ADD YOUR CODE HERE
        #NotImplemented()
        """Return the movement cost for the given action.
        
        Costs are based on employee rank encoded by car index i:
         - car 0 (A) costs 26, car 1 (B) costs 25, ..., car 25 (Z) costs 1.
        This is computed as 26 - i.
        """
        i, _ = action
        return 26 - i
    
    # Read a parking problem from text containing a grid of tiles
    @staticmethod
    def from_text(text: str) -> 'ParkingProblem':
        passages =  set()
        cars, slots = {}, {}
        lines = [line for line in (line.strip() for line in text.splitlines()) if line]
        width, height = max(len(line) for line in lines), len(lines)
        for y, line in enumerate(lines):
            for x, char in enumerate(line):
                if char != "#":
                    passages.add(Point(x, y))
                    if char == '.':
                        pass
                    elif char in "ABCDEFGHIJ":
                        cars[ord(char) - ord('A')] = Point(x, y)
                    elif char in "0123456789":
                        slots[int(char)] = Point(x, y)
        problem = ParkingProblem()
        problem.passages = passages
        problem.cars = tuple(cars[i] for i in range(len(cars)))
        problem.slots = {position:index for index, position in slots.items()}
        problem.width = width
        problem.height = height
        return problem

    # Read a parking problem from file containing a grid of tiles
    @staticmethod
    def from_file(path: str) -> 'ParkingProblem':
        with open(path, 'r') as f:
            return ParkingProblem.from_text(f.read())
    
