import random
import math
import time
import os
import itertools
import numpy as np
import csv
from tqdm import tqdm
from utils import valeur_kna, generate_initial_solution, generate_neighbor_solution, print_solution

# Fonction de base pour le recuit simulé
def recuit_simule(items, capacity, t0, mu, n1, n2, x_i_init=None):
    start_time = time.time()

    # Générer une solution initiale aléatoire ou utiliser une solution initiale fournie
    if x_i_init is None:
        x_i = generate_initial_solution(items, capacity)
    else:
        x_i = x_i_init
        
    f_xi = valeur_kna(x_i, items)[1]  # Profit total de la solution initiale
    t_k = t0  # Température initiale
    
    total_iterations = n1 * n2 
    
    # Boucle principale : n1 changements de température
    with tqdm(total=total_iterations, desc="Recuit simulé en cours...") as pbar:
        for k in range(n1):
            # print(f"\n--- Changement de température {k + 1} ---")
            # print(f"Température actuelle : {t_k:.2f}")
            
            # Boucle interne : n2 mouvements à température t_k
            for i in range(n2):
                # print(f"\n--- Mouvement {i + 1} ---")
                # print("\033[92m" + "Solution actuelle :" + "\033[0m", end=" ")
                # print_solution(x_i, f_xi)
                
                # Générer un voisin
                y = generate_neighbor_solution(x_i, items, capacity)
                f_y = valeur_kna(y, items)[1]  
                delta_f = f_y - f_xi  
                
                # print("Voisin généré :")
                # print_solution(y, f_y)

                # Si le voisin est meilleur (delta_f > 0), on l'accepte directement
                if delta_f > 0:
                    # print("Le voisin est meilleur. On l'accepte directement.")
                    x_i, f_xi = y, f_y  # Accepter le voisin
                # Si le voisin est moins bon (delta_f <= 0), on applique la règle de Metropolis
                else:
                    p = random.uniform(0, 1)  # Tirage aléatoire
                    metropolis = math.exp(delta_f / t_k)  # Probabilité d'acceptation
                    if p <= metropolis:
                        # print(f"Le voisin est moins bon, mais on l'accepte avec une probabilité (p = {p:.4f} <= Metropolis = {metropolis:.4f}).")
                        x_i, f_xi = y, f_y  # Accepter le voisin avec une certaine probabilité
                    # else:
                        # print(f"Le voisin est moins bon et on le rejette (p = {p:.4f} > Metropolis = {metropolis:.4f}).")
                pbar.update(1)
            
            t_k *= mu # Refroidissement

    end_time = time.time()
    print("\n--- Résultat final ---")
    print("Solution finale :")
    print_solution(x_i, f_xi)
    print("Temps d'exécution : ", round(end_time - start_time, 2), "secondes")
    return x_i, valeur_kna(x_i, items), round(end_time - start_time, 2)

# Fonction pour run plusieurs recuit tests
def run_multiple_recuit_tests(
    objets, capacite_max, file_, t0_values, mu_values, n1_values, n2_values,
    repetitions=10, max_output_dir="Dump/recuit"
):
    results = []

    # Créer toutes les combinaisons possibles de paramètres
    param_combinations = list(itertools.product(t0_values, mu_values, n1_values, n2_values))

    for t0, mu, n1, n2 in param_combinations:
        profits = []
        times = []
        weights = []

        for _ in range(repetitions):
            sol_init = generate_initial_solution(objets, capacite_max)
            _, (weight, profit), exec_time = recuit_simule(objets, capacite_max, t0, mu, n1, n2, sol_init)
            profits.append(profit)
            times.append(exec_time)
            weights.append(weight)

        avg_profit = np.mean(profits)
        avg_time = np.mean(times)
        avg_weight = np.mean(weights)

        results.append((t0, mu, n1, n2, int(avg_weight), int(avg_profit), round(avg_time, 2)))

    # Sauvegarder les résultats dans un fichier CSV
    os.makedirs(max_output_dir, exist_ok=True)
    file_path = os.path.join(max_output_dir, f"results_recuit_global_{file_}.csv")
    with open(file_path, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([f"# Capacité maximale du sac à dos : {capacite_max} kg"])
        writer.writerow(["t0", "mu", "n1", "n2", "Poids", "Profit", "Temps d'exécution (s)"])
        for row in results:
            writer.writerow(row)

    print(f"Les résultats moyens (après {repetitions} répétitions) ont été exportés dans {file_path}")