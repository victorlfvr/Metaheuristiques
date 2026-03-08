import csv
import os
import statistics
import time
import pandas as pd

from matplotlib import pyplot as plt
from utils import valeur_kna, generate_initial_solution, generate_neighbor_solution, print_solution

# Fonction de base pour le Hill Climbing
def hill_climbing(items, capacity, max_iter=1000, x_init=None):
    start_time = time.time()
    
    # Utilisation de la solution initiale passée en paramètre si disponible, sinon génération d'une solution initiale
    if x_init is None:
        current_solution = generate_initial_solution(items, capacity)
    else:
        current_solution = x_init
    
    current_weight, current_profit = valeur_kna(current_solution, items)
    
    # Boucle principale de Hill Climbing
    for iteration in range(max_iter):
        print(f"\n--- Itération {iteration + 1} ---")
        print("\033[92m" + "Solution actuelle :" + "\033[0m", end=" ")
        print_solution(current_solution, current_profit)
        
        # Générer un voisin
        neighbor_solution = generate_neighbor_solution(current_solution, items, capacity)
        neighbor_weight, neighbor_profit = valeur_kna(neighbor_solution, items)
        
        print("\nVoisin généré :")
        print_solution(neighbor_solution, neighbor_profit)
        
        # Si le voisin est meilleur, on le prend comme nouvelle solution
        if neighbor_profit > current_profit and neighbor_weight <= capacity:
            print("Le voisin est meilleur. On remplace la solution actuelle.")
            current_solution = neighbor_solution
            current_weight, current_profit = neighbor_weight, neighbor_profit
        else:
            print("Le voisin n'est pas meilleur. On reste sur la solution actuelle.")
        
    exec_time = time.time() - start_time
    
    print("\n--- Résultat final ---")
    print("Meilleure solution trouvée :")
    print_solution(current_solution, current_profit)
    print("Temps d'exécution : ", round(exec_time, 2), "secondes")
    
    return current_solution, (current_weight, current_profit), round(exec_time, 2)

# Fonction pour exécuter plusieurs tests de Hill Climbing avec différentes valeurs d'itérations
def plot_hill_climbing(objets, capacite_max, iter_values, n_runs=10):
    all_results = []

    for max_iter in iter_values:
        profits = []
        times = []

        print(f"\n>>> Analyse pour {max_iter} itérations")

        for i in range(n_runs):
            sol_init = generate_initial_solution(objets, capacite_max)
            _, (_, profit), exec_time = hill_climbing(objets, capacite_max, max_iter, sol_init)
            profits.append(profit)
            times.append(exec_time)

        profit_moy = statistics.mean(profits)
        profit_ecart = statistics.stdev(profits)
        time_moy = statistics.mean(times)

        print(f"  → Profit moyen = {profit_moy:.2f}, écart-type = {profit_ecart:.2f}, temps moyen = {time_moy:.3f}s")

        all_results.append([max_iter, profit_moy, profit_ecart, time_moy])

    return all_results

# Fonction pour tracer les résultats de Hill Climbing grace aux résultats de la fonction plot_hill_climbing
def csv_hill_climbing(results, file_, path="Dump/hill_climbing/"):
    if not os.path.exists(path):
        os.makedirs(path)

    file_name = os.path.join(path, f"results_hill_climbing_{file_}.csv")
    with open(file_name, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["max_iter", "profit_moyen", "ecart_type", "temps_moyen"])
        for row in results:
            writer.writerow(row)

    print(f"Les résultats ont été exportés dans {file_name}")
    
# Fonction pour tracer les résultats de Hill Climbing grace aux résultats de la fonction plot_hill_climbing
def plot_hill_climbing_results(csv_filename, save_figs=False, output_folder="Dump/graphs/hill_climbing"):
    df = pd.read_csv(csv_filename)
    plt.figure(figsize=(10, 6))

    # Courbe du profit moyen SANS barres d'erreur
    plt.plot(df['max_iter'], df['profit_moyen'], marker='o', linestyle='-', label='Profit moyen')

    # Affichage du temps moyen à côté de chaque point
    for i in range(len(df)):
        x = df['max_iter'][i]
        y = df['profit_moyen'][i] + 1  # léger décalage vertical pour que le texte ne touche pas le point
        t = df['temps_moyen'][i]
        plt.annotate(f"{t:.3f}s", (x, y), ha='center', fontsize=9)

    plt.xlabel("Nombre max d'itérations")
    plt.ylabel("Profit moyen")
    plt.title("Évolution du profit selon le nombre max d’itérations (Hill Climbing)")
    plt.grid(True)
    plt.legend()

    if save_figs:
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
        save_path = os.path.join(output_folder, "hill_climbing_profit_vs_iter.png")
        plt.savefig(save_path, dpi=300)
        print(f"Graphique sauvegardé dans : {save_path}")

    plt.show()