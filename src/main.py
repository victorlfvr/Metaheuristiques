import argparse
import os
import time
from utils import read_kna, csv_recuit_global, csv_tabou, csv_hill_climbing, save_fitness_graph_genetic, generate_initial_solution, plot_recuit_results, plot_tabou_results
from recuit_simule import recuit_simule, run_multiple_recuit_tests
from tabou import tabou_search, run_multiple_tabou_tests
from Hill_Climbing import hill_climbing, plot_hill_climbing_results, csv_hill_climbing, plot_hill_climbing
from genetic import algorithme_genetique, test_genetic_series, analyze_genetic_results_from_csv
from simplexe import simplexe


if __name__ == '__main__':
    
    parser = argparse.ArgumentParser(description='Solve knapsack problem')
    parser.add_argument('--file', type=str, help='Path to the knapsack file')
    parser.add_argument('--recuit', action='store_true', help='Run the simulated annealing algorithm')
    parser.add_argument('--tabou', action='store_true', help='Run the tabu search algorithm')
    parser.add_argument('--hill', action='store_true', help='Run the hill climbing algorithm')
    parser.add_argument('--genetic', action='store_true', help='Run the genetic algorithm')
    parser.add_argument('--simplexe', action='store_true', help='Run the linear programming simplex algorithm')
    args = parser.parse_args()
    
    
    "Test Lecture de fichiers"
    if args.file:
        print("\n------------Lecture de fichier------------")
        capacite_max, objets = read_kna(args.file)
        print("\033[93m" + "\nListe des objets disponibles :" + "\033[0m")
        # Afficher poids et valuers des objets
        for idx, obj in enumerate(objets):
            print(f"Objet \033[93m{idx + 1} \033[0m: poids = {obj['weight']}, profit = {obj['profit']}")
        print("\033[93m" + "\nCapacité maximale du sac à dos :" + "\033[0m", capacite_max)
            
    "Test Recuit simulé"
    if args.recuit:
        print("\n------------Recuit simulé------------")
        start_global = time.time() 
        # Listes des paramètres à tester
        t0_values = [500, 750, 1000] # Température initiale
        mu_values = [0.85, 0.90, 0.95, 0.99] # Facteur de refroidissement
        n1_values = [10, 30, 50] # Nombre de changements de température
        n2_values = [10, 30, 50] # Nombre de mouvements à chaque température
        
        """
        # Tableau pour stocker les résultats
        results = []  # Chaque ligne pourra contenir t0, mu, n1, n2, poids, profit, temps d'exécution
        
        # Parcourir toutes les combinaisons
        for t0 in t0_values:
            for mu in mu_values:
                for n1 in n1_values:
                    for n2 in n2_values:
                        print(f"\nTest pour t0={t0}, mu={mu}, n1={n1}, n2={n2}")
                        # Option 1 : Utiliser la même solution initiale pour tous les tests de la même instance
                        solution_initiale = generate_initial_solution(objets, capacite_max)
                        
                        # Exécuter le recuit simulé
                        sol_opt, valeur_opt, exec_time = recuit_simule(objets, capacite_max, t0, mu, n1, n2, solution_initiale.copy())
                        
                        # Enregistrer les résultats (Poids, Profit et Temps)
                        results.append((t0, mu, n1, n2, valeur_opt[0], valeur_opt[1], exec_time))
                        
        # Enregistrer les résultats dans un fichier CSV par exemple avec une fonction csv_recuit_globale ou similaire
        file_ = '-'.join(os.path.splitext(os.path.basename(args.file))[0].split('-')[:3])
        csv_recuit_global(results, capacite_max, file_)
        plot_recuit_results("Dump/recuit/results_recuit_global_pi-15-100.csv", save_figs=True)
        """
        
        file_ = '-'.join(os.path.splitext(os.path.basename(args.file))[0].split('-')[:3])
        
        run_multiple_recuit_tests(
        objets, capacite_max, file_,
        t0_values, mu_values, n1_values, n2_values,
        repetitions=10
        )

        plot_recuit_results(f"Dump/recuit/results_recuit_global_{file_}.csv", save_figs=True)
        
        total_time = time.time() - start_global
        print("\n\033[91m" + f"Temps total d'exécution du recuit simulé : {total_time:.2f} secondes" + "\033[0m")
    
    "Test Tabou"
    if args.tabou:
        print("\n--------------Tabou--------------")
        max_iter = 1000 # Nombre d'itérations
        tabu_size_list = [5, 10, 20] # Taille de la liste taboue
        num_neighbors_list = [5, 10, 20] # Nombre de voisins à générer
        results = []
        
        # solution_initiale = generate_initial_solution(objets, capacite_max)
        """
        for tabu_size in tabu_size_list:
            for num_neighbors in num_neighbors_list:
                print("\033[93m" + f"\nTaille de la liste taboue : {tabu_size} | Nombre de voisins : {num_neighbors}" + "\033[0m")
                sol_opt, valeur_opt, exec_time = tabou_search(objets, capacite_max, max_iter, tabu_size, num_neighbors, solution_initiale)
                print("\033[93m" + "\nSolution optimale :" + "\033[0m")
                print(f"Poids = {valeur_opt[0]} | Profit = {valeur_opt[1]}")
                print(f"Temps d'exécution : {exec_time:.2f} secondes")
                
                results.append((tabu_size, num_neighbors, valeur_opt[0], valeur_opt[1], exec_time))

        
        """
        file_ = '-'.join(os.path.splitext(os.path.basename(args.file))[0].split('-')[:3])
        
        # csv_tabou(max_iter, results, file_)
        # plot_tabou_results(file_)
        
        run_multiple_tabou_tests(objets, capacite_max, file_, max_iter=1000, repetitions=10)


        
    "Test Hill Climbing"
    if args.hill:
        print("\n--------------Hill Climbing--------------")
        
        iter_values = [10, 50, 100, 200, 500, 1000, 2000, 5000]

        file_prefix = '-'.join(os.path.splitext(os.path.basename(args.file))[0].split('-')[:3])
        csv_path = f"Dump/hill_climbing/results_hill_climbing_{file_prefix}.csv"

        results = plot_hill_climbing(objets, capacite_max, iter_values, n_runs=10)
        csv_hill_climbing(results, file_=file_prefix)

        plot_hill_climbing_results(csv_path, save_figs=True)
        
        
    "Test Genetic Algorithm"
    if args.genetic:
        print("\n--------------Genetic Algorithm--------------")
    
        start_time = time.time()
        start_time_30 = time.time()
        
        population_sizes = [20, 50, 100]
        generations_list = [500, 1000, 2000]
        mutation_rates = [0.01, 0.05, 0.1]
        n_runs = 5

        file_prefix = os.path.splitext(os.path.basename(args.file))[0].split(".")[0]


        # Tests pour taux de remplissage initial à 30 %
        test_genetic_series(objets, capacite_max, 0.3, population_sizes, generations_list, mutation_rates, n_runs, file_prefix + "_30")
        end_time_30 = time.time()
        total_time_30 = end_time_30 - start_time_30
        print(f"Temps total d'exécution pour les tests génétiques (30%) : {total_time_30:.2f} secondes")
        start_time_70 = time.time()
        # Tests pour taux de remplissage initial à 70 %
        test_genetic_series(objets, capacite_max, 0.7, population_sizes, generations_list, mutation_rates, n_runs, file_prefix + "_70")
        end_time_70 = time.time()
        total_time_70 = end_time_70 - start_time_70
        print(f"Temps total d'exécution pour les tests génétiques (70%) : {total_time_70:.2f} secondes")    
        end_time = time.time()
        total_time = end_time - start_time
        print(f"Temps total d'exécution pour les tests génétiques : {total_time:.2f} secondes")
        
    "Test Simplexe"
    if args.simplexe:
        print("\n-------------- Simplexe --------------")
        
        # Exécuter l'algorithme du simplexe
        selected_items, total_weight, total_profit, exec_time = simplexe(objets, capacite_max)
        
        print("\n--- Résultat final ---")
        print("Solution finale :")
        print(f"Poids = {total_weight} | Profit = {total_profit} | Temps d'exécution : {exec_time} secondes")
