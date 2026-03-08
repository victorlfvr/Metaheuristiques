import time
import numpy as np
from tqdm import tqdm
from utils import valeur_kna, generate_initial_solution, generate_neighbor_solution, print_solution, csv_tabou, plot_tabou_results

# Fonction de base pour la recherche tabou
def tabou_search(items, capacity, max_iter, tabu_size, num_neighbors=10, x_i_init=None):
    start_time = time.time()
    
    # Générer une solution initiale aléatoire ou utiliser une solution initiale fournie
    if x_i_init is None:
        x_i = generate_initial_solution(items, capacity)
    else:
        x_i = x_i_init
    
    f_xi = valeur_kna(x_i, items)[1]  # Profit total de la solution initiale
    tabu_list = []  # Liste taboue
    t = 0  # Compteur d'itérations

    with tqdm(total=max_iter, desc="Recherche Tabou en cours...") as pbar:
        while t < max_iter:
            # print(f"\n--- Itération {t + 1} ---")
            # print("\033[92m" + "Solution actuelle :" + "\033[0m", end=" ")
            # print_solution(x_i, f_xi)
            
            # On génère plusieurs voisins
            neighbors = [generate_neighbor_solution(x_i, items, capacity) for _ in range(num_neighbors)]
            neighbors_fitness = [valeur_kna(neighbor, items)[1] for neighbor in neighbors]

            # print("\nVoisins générés :")
            # for idx, (neighbor, fitness) in enumerate(zip(neighbors, neighbors_fitness)):
                # print(f"Voisin {idx + 1}: ", end="")
                # print_solution(neighbor, fitness)
            
            # Filtrer les voisins pour ne pas prendre ceux dans la liste taboue
            valid_neighbors = []
            valid_fitness = []
            for neighbor, fitness in zip(neighbors, neighbors_fitness):
                if neighbor not in tabu_list:
                    valid_neighbors.append(neighbor)
                    valid_fitness.append(fitness)
            
            # Choisir le meilleur voisin valide si la liste n'est pas vide
            if not valid_neighbors:
                # print("Aucun voisin valide trouvé. Arrêt de l'algorithme.")
                break
            best_index = valid_fitness.index(max(valid_fitness))
            x_voisin = valid_neighbors[best_index]
            f_xv = valid_fitness[best_index]
            
            # print("\nMeilleur voisin valide :")
            # print_solution(x_voisin, f_xv)
            
            # Si la valeur voisine est meilleure que la valeur actuelle
            if f_xv > f_xi:
                # print("La valeur voisine est meilleure. On remplace la solution actuelle.")
                x_i = x_voisin
                f_xi = f_xv
            # Si la valeur voisine est moins bonne que la valeur actuelle
            else:
                # print("La valeur voisine est moins bonne. On remplace la solution actuelle et on ajoute l'ancienne à la liste taboue.")
                tabu_list.append(x_i)  # Ajouter l'ancienne solution à la liste taboue
                if len(tabu_list) > tabu_size:
                    removed_solution = tabu_list.pop(0)
                    # print("\nSolution retirée de la liste tabou :")
                    # print_solution(removed_solution, valeur_kna(removed_solution, items)[1])
                x_i = x_voisin
                f_xi = f_xv
            
            # Afficher l'état actuel de la liste tabou
            # print("\nÉtat actuel de la liste tabou :")
            # if tabu_list:
                # for idx, sol in enumerate(tabu_list):
                    # print(f"Solution taboue {idx + 1}: ", end="")
                    # print_solution(sol, valeur_kna(sol, items)[1])
            # else:
                # print("La liste tabou est vide.")
            
            t += 1
            pbar.update(1)
    
    exec_time = time.time() - start_time
    
    print("\n--- Résultat final ---")
    print("Meilleure solution trouvée :")
    print_solution(x_i, f_xi)
    print("Temps d'exécution : ", round(exec_time, 2), "secondes")
    return x_i, valeur_kna(x_i, items), round(exec_time, 2)

# Fonction pour exécuter plusieurs tests de recherche tabou
def run_multiple_tabou_tests(objets, capacite_max, file_, max_iter=1000, tabu_size_list=[5, 10, 20], num_neighbors_list=[5, 10, 20], repetitions=10):
    results_dict = {}

    for tabu_size in tabu_size_list:
        for num_neighbors in num_neighbors_list:
            profits = []
            times = []

            for _ in tqdm(range(repetitions), desc=f"TabuSize={tabu_size}, Neighbors={num_neighbors}"):
                print("\033[93m" + "Répétition n°" + str(_ + 1) + "\033[0m")
                sol_init = generate_initial_solution(objets, capacite_max)
                _, valeur_opt, exec_time = tabou_search(objets, capacite_max, max_iter, tabu_size, num_neighbors, sol_init)
                profits.append(valeur_opt[1])
                times.append(exec_time)

            avg_profit = np.mean(profits)
            avg_time = np.mean(times)
            results_dict[(tabu_size, num_neighbors)] = (avg_profit, avg_time)

    # Formater les résultats pour sauvegarde CSV
    results = []
    for (tabu_size, num_neighbors), (avg_profit, avg_time) in results_dict.items():
        poids_exemple = 0  # facultatif ici
        results.append((tabu_size, num_neighbors, poids_exemple, round(avg_profit), round(avg_time, 2)))

    # Sauvegarder CSV et graphiques
    csv_tabou(max_iter, results, file_)
    plot_tabou_results(file_)
