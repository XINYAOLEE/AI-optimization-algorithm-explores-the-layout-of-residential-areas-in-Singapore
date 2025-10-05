# AI-optimization-algorithm-explores-the-layout-of-residential-areas-in-Singapore

# Step 1: Import basic libraries
import math
import random
import matplotlib.pyplot as plt

# Step 2: Define objective functions to optimize

def function1(x):
    """First objective function to optimize: f(x) = -x^2"""
    return -x**2

def function2(x):
    """Second objective function to optimize: f(x) = -(x-2)^2"""
    return -(x-2)**2

# Step 3: Helper functions

def index_of(a, lst):
    """Return the index of value a in list lst, or -1 if not found."""
    try:
        return lst.index(a)
    except ValueError:
        return -1

def sort_by_values(list1, values):
    """Sort list1 by the corresponding values in values and return the sorted list1."""
    paired = list(zip(list1, values))
    paired.sort(key=lambda x: x[1])
    return [x[0] for x in paired]

# Step 4: NSGA-II Algorithm Implementation (Simplified Example)

import importlib.util
import sys
import os
import random
import math

# Dynamically import function1 and function2 from step2_objective_functions.py
spec = importlib.util.spec_from_file_location(
    "step2_objective_functions",
    os.path.join(os.path.dirname(__file__), "step2_objective_functions.py")
)
step2 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(step2)
function1 = step2.function1
function2 = step2.function2

POP_SIZE = 50
MAX_GEN = 50
CROSS_RATE = 0.9
MUT_RATE = 0.1
BOUNDS = (-10, 10)

class Individual:
    def __init__(self, x):
        self.x = x
        self.f1 = function1(x)
        self.f2 = function2(x)
        self.rank = None
        self.crowding_distance = 0

    def __repr__(self):
        return f"x={self.x:.2f}, f1={self.f1:.2f}, f2={self.f2:.2f}, rank={self.rank}, cd={self.crowding_distance:.2f}"

def dominates(ind1, ind2):
    return (ind1.f1 >= ind2.f1 and ind1.f2 >= ind2.f2) and (ind1.f1 > ind2.f1 or ind1.f2 > ind2.f2)

def fast_non_dominated_sort(pop):
    fronts = [[]]
    S = {}
    n = {}
    rank = {}
    for p in pop:
        S[p] = []
        n[p] = 0
        for q in pop:
            if dominates(p, q):
                S[p].append(q)
            elif dominates(q, p):
                n[p] += 1
        if n[p] == 0:
            rank[p] = 0
            p.rank = 0
            fronts[0].append(p)
    i = 0
    while fronts[i]:
        next_front = []
        for p in fronts[i]:
            for q in S[p]:
                n[q] -= 1
                if n[q] == 0:
                    rank[q] = i + 1
                    q.rank = i + 1
                    next_front.append(q)
        i += 1
        fronts.append(next_front)
    return fronts[:-1]

def calculate_crowding_distance(front):
    l = len(front)
    if l == 0:
        return
    for ind in front:
        ind.crowding_distance = 0
    for m in ['f1', 'f2']:
        front.sort(key=lambda x: getattr(x, m))
        setattr(front[0], 'crowding_distance', float('inf'))
        setattr(front[-1], 'crowding_distance', float('inf'))
        m_values = [getattr(ind, m) for ind in front]
        m_min = min(m_values)
        m_max = max(m_values)
        if m_max == m_min:
            continue
        for i in range(1, l-1):
            prev = getattr(front[i-1], m)
            next = getattr(front[i+1], m)
            front[i].crowding_distance += (next - prev) / (m_max - m_min)

def tournament_selection(pop):
    i, j = random.sample(range(len(pop)), 2)
    if pop[i].rank < pop[j].rank:
        return pop[i]
    elif pop[i].rank > pop[j].rank:
        return pop[j]
    else:
        return pop[i] if pop[i].crowding_distance > pop[j].crowding_distance else pop[j]

def crossover(parent1, parent2):
    if random.random() < CROSS_RATE:
        alpha = random.random()
        child_x = alpha * parent1.x + (1 - alpha) * parent2.x
        return Individual(child_x)
    return Individual(parent1.x)

def mutate(ind):
    if random.random() < MUT_RATE:
        ind.x += random.uniform(-1, 1)
        ind.x = min(max(ind.x, BOUNDS[0]), BOUNDS[1])
        ind.f1 = function1(ind.x)
        ind.f2 = function2(ind.x)

def nsga2():
    pop = [Individual(random.uniform(*BOUNDS)) for _ in range(POP_SIZE)]
    # 初始化：为初始种群分配rank和crowding_distance
    init_fronts = fast_non_dominated_sort(pop)
    for front in init_fronts:
        calculate_crowding_distance(front)

    for gen in range(MAX_GEN):
        offspring = []
        while len(offspring) < POP_SIZE:
            p1 = tournament_selection(pop)
            p2 = tournament_selection(pop)
            child = crossover(p1, p2)
            mutate(child)
            offspring.append(child)
        combined = pop + offspring
        fronts = fast_non_dominated_sort(combined)
        new_pop = []
        for front in fronts:
            calculate_crowding_distance(front)
            front.sort(key=lambda x: (-x.rank, -x.crowding_distance))
            if len(new_pop) + len(front) <= POP_SIZE:
                new_pop.extend(front)
            else:
                front.sort(key=lambda x: -x.crowding_distance)
                new_pop.extend(front[:POP_SIZE - len(new_pop)])
                break
        pop = new_pop
        if gen % 10 == 0 or gen == MAX_GEN - 1:
            print(f"Generation {gen}: Front 0 size = {len(fronts[0])}")
    return pop, fronts[0]

if __name__ == "__main__":
    final_pop, pareto_front = nsga2()
    print("Pareto Front:")
    for ind in pareto_front:
        print(ind)
