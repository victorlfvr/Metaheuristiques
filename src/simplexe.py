import numpy as np
import pulp
from pulp import LpMaximize, LpProblem, LpVariable, lpSum
import time

def simplexe(items, capacity):
    start_time = time.time()
    
    num_items = len(items)
    
    # Définition du problème de programmation linéaire
    prob = LpProblem("Knapsack_Problem", LpMaximize)
    
    # x[i] = 1 si l'objet i est pris, 0 sinon
    x = [LpVariable(f"x{i}", cat='Binary') for i in range(num_items)]
    
    # Fonction objectif : maximiser le profit total
    prob += lpSum(items[i]['profit'] * x[i] for i in range(num_items)), "Total_Profit"
    
    # Contrainte de capacité : ne pas dépasser la capacité max du sac
    prob += lpSum(items[i]['weight'] * x[i] for i in range(num_items)) <= capacity, "Capacity_Constraint"
    
    # Résolution du problème
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    
    # Extraction de la solution optimale
    selected_items = [i+1 for i in range(num_items) if x[i].value() == 1]
    total_weight = sum(items[i]['weight'] for i in range(num_items) if x[i].value() == 1)
    total_profit = sum(items[i]['profit'] for i in range(num_items) if x[i].value() == 1)
    exec_time = round(time.time() - start_time, 2)
    
    return selected_items, total_weight, total_profit, exec_time