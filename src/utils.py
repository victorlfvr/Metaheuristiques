import os
import csv
import random
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Fonction pour lire les fichiers KNA (extention créée pour le projet)
def read_kna(file_path):
    with open(file_path, 'r') as file:
        lines = file.readlines()
        
        capacite_max = None
        objets = []
        data_section = False
        
        for line in lines:
            line = line.strip()
            
            if line.startswith("MAX_CAPACITY:"):
                capacite_max = int(line.split()[1])
            
            elif line.startswith("DATA"):  # Début de la section DATA
                data_section = True
                continue  # Passer la ligne d'en-tête
            
            elif data_section and line:
                parts = line.split()
                if len(parts) == 3:  # ID, Profit, Poids
                    _, profit, weight = map(int, parts)
                    objets.append({'weight': weight, 'profit': profit})
    
    return capacite_max, objets

# Fonction pour calculer le profit et le poids d'une solution
def valeur_kna(solution, items):
    """Calcule le profit total et le poids total d'une solution."""
    total_weight = sum(items[i]['weight'] for i in range(len(solution)) if solution[i] == 1)
    total_profit = sum(items[i]['profit'] for i in range(len(solution)) if solution[i] == 1)
    return total_weight, total_profit

# Fonction pour générer une solution initiale  
def generate_initial_solution(items, capacity, percent_filled=0.3):
    """Génère une solution initiale valide remplissant environ 30% de la capacité du sac à dos."""
    solution = [0] * len(items)  # Solution vide (liste de 0)
    weight = 0
    target_weight = percent_filled * capacity  # Objectif de remplissage à 30%
    
    indices = list(range(len(items)))
    random.shuffle(indices)  # Mélanger les indices pour une sélection aléatoire

    for i in indices:
        if weight + items[i]['weight'] <= target_weight:  # Vérifier la limite des 30%
            solution[i] = 1
            weight += items[i]['weight']

        if weight >= target_weight:  # Arrêter si on atteint environ 30%
            break

    return solution

# Fonction pour générer une solution voisine
def generate_neighbor_solution(solution, items, capacity):
    """Génère une solution voisine en modifiant un élément de la solution initiale."""
    new_solution = solution[:]  
    indices_ones = [i for i in range(len(solution)) if solution[i] == 1]  # Objets pris
    indices_zeros = [i for i in range(len(solution)) if solution[i] == 0]  # Objets non pris

    if not indices_ones or not indices_zeros:
        return new_solution  # Aucune modification possible

    # Supprimer un objet pris (mettre un 0)
    remove_idx = random.choice(indices_ones)
    new_solution[remove_idx] = 0

    # Essayer d'ajouter un nouvel objet tant que la capacité est respectée
    random.shuffle(indices_zeros)
    for add_idx in indices_zeros:
        new_solution[add_idx] = 1
        weight, _ = valeur_kna(new_solution, items)
        if weight <= capacity:
            return new_solution  # Solution valide trouvée
        new_solution[add_idx] = 0  # Annuler si dépassement

    return new_solution  

def print_solution(solution, profit):
        selected_items = [i + 1 for i, val in enumerate(solution) if val == 1]  
        print(f"Objets sélectionnés : {selected_items}, Profit = {profit}")
        
# Fonction pour sauvegarder un graphe de fitness
def save_fitness_graph_genetic(fitness_values, filename="fitness_evolution_genetic.png", folder="Dump/graphs/genetic"):
    """Génère et enregistre un graphe de l'évolution de la fitness au cours des générations pour l'algorithme génétique."""
    if not os.path.exists(folder):
        os.makedirs(folder)
    
    plt.figure()
    plt.plot(fitness_values, marker='o', linestyle='-', color='g', label='Fitness')
    plt.xlabel("Générations")
    plt.ylabel("Valeur de Fitness")
    plt.title("Évolution de la Fitness (Algorithme Génétique)")
    plt.legend()
    plt.grid()
    
    save_path = os.path.join(folder, filename)
    plt.savefig(save_path)
    plt.close()
    print(f"Graphique sauvegardé : {save_path}")

def csv_recuit_global(results, capacity, file_, folder="Dump/recuit/"):
    # Créer un nom de fichier unique pour cette exécution
    file_name = os.path.join(folder, f"results_recuit_global_{file_}.csv")
    with open(file_name, mode='w', newline='') as f:
        writer = csv.writer(f)
        # Écrire l'en-tête du fichier CSV (commentaire sur la capacité, puis le header)
        writer.writerow([f"# Capacité maximale du sac à dos : {capacity} kg"])
        writer.writerow(["t0", "mu", "n1", "n2", "Poids", "Profit", "Temps d'exécution (s)"])
        
        # Écrire les résultats, chaque ligne correspondant à une combinaison de paramètres
        for row in results:
            writer.writerow(row)
    
    print(f"Les résultats ont été exportés dans {file_name}")

    
def csv_tabou(max_iter, results, file_, path="Dump/tabou/"):
    # Mettre un nom de fichier unique pour chaque exécution
    file_name = os.path.join(path, f"results_tabou_{file_}.csv")
    with open(file_name, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Écrire l'en-tête du fichier CSV
        writer.writerow([f"# Nombre d'itérations : {max_iter}"])
        writer.writerow(["Taille de la liste taboue", "Nombre de voisins", "Poids", "Profit", "Temps d'exécution (s)"])
        
        # Écrire les données pour chaque test
        for tabu_size, num_neighbors, weight, profit, exec_time in results:
            writer.writerow([tabu_size, num_neighbors, weight, profit, exec_time])

    print(f"Les résultats ont été exportés dans {file_name}")
    
def csv_hill_climbing(max_iter, results, file_, path="Dump/hill_climbing/"):
    # Mettre un nom de fichier unique pour chaque exécution
    file_name = os.path.join(path, f"results_hill_climbing_{file_}.csv")
    with open(file_name, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Écrire l'en-tête du fichier CSV
        writer.writerow([f"# Nombre d'itérations : {max_iter}"])
        writer.writerow(["Poids", "Profit", "Temps d'exécution (s)"])
        
        # Écrire les données pour chaque test
        for weight, profit, exec_time in results:
            writer.writerow([weight, profit, exec_time])

    print(f"Les résultats ont été exportés dans {file_name}")
    
def csv_genetic(pop_size, generations, mutation_rate, results, file_, path="Dump/genetic/"):
    # Mettre un nom de fichier unique pour chaque exécution
    file_name = os.path.join(path, f"results_genetic_{file_}.csv")
    with open(file_name, mode='w', newline='') as file:
        writer = csv.writer(file)
        # Écrire l'en-tête du fichier CSV
        writer.writerow([f"# Taille de la population : {pop_size} | Nombre de générations : {generations} | Taux de mutation : {mutation_rate}"])
        writer.writerow(["Poids", "Profit", "Temps d'exécution (s)"])
        
        # Écrire les données pour chaque test
        for weight, profit, exec_time in results:
            writer.writerow([weight, profit, exec_time])

    print(f"Les résultats ont été exportés dans {file_name}")
    
    
    
def plot_recuit_results(csv_filename, save_figs=False, output_folder="Dump/graphs/recuit"):
    df = pd.read_csv(csv_filename, comment='#')
    
    # Exemple 1 : Graphique du Profit en fonction de mu pour t0=500, n1=30 et n2=30
    df_subset = df[(df['t0'] == 500) & (df['n1'] == 30) & (df['n2'] == 30)]
    plt.figure(figsize=(8, 5))
    plt.plot(df_subset['mu'], df_subset['Profit'], marker='o', linestyle='-')
    plt.xlabel("Mu")
    plt.ylabel("Profit")
    plt.title("Impact de mu sur le Profit (t0=500, n1=30, n2=30)")
    plt.grid(True)
    if save_figs:
        plt.savefig(f"{output_folder}/profit_vs_mu.png", dpi=300)
    
    # Exemple 2 : Graphique du Temps d'exécution en fonction de n2 pour t0=500, mu=0.85, n1=30
    df_subset2 = df[(df['t0'] == 500) & (df['mu'] == 0.85) & (df['n1'] == 30)]
    plt.figure(figsize=(8, 5))
    plt.plot(df_subset2['n2'], df_subset2["Temps d'exécution (s)"], marker='s', linestyle='-', color='r')
    plt.xlabel("n2 (nombre de mouvements à température constante)")
    plt.ylabel("Temps d'exécution (s)")
    plt.title("Temps d'exécution en fonction de n2 (t0=500, mu=0.85, n1=30)")
    plt.grid(True)
    if save_figs:
        plt.savefig(f"{output_folder}/time_vs_n2.png", dpi=300)
    
    # Exemple 3 : Comparaison du Profit en fonction de t0 pour mu=0.85, n1=30 et n2=30
    df_subset3 = df[(df['mu'] == 0.85) & (df['n1'] == 30) & (df['n2'] == 30)]
    plt.figure(figsize=(8, 5))
    plt.plot(df_subset3['t0'], df_subset3['Profit'], marker='^', linestyle='--', color='g')
    plt.xlabel("t0 (Température initiale)")
    plt.ylabel("Profit")
    plt.title("Profit en fonction de t0 (mu=0.85, n1=30, n2=30)")
    plt.grid(True)
    if save_figs:
        plt.savefig(f"{output_folder}/profit_vs_t0.png", dpi=300)
    
    # Exemple 4 : Graphique 3D ou heatmap pour visualiser Profit en fonction de n1 et n2 pour un t0 et mu fixes
    df_subset4 = df[(df['t0'] == 500) & (df['mu'] == 0.85)]
    pivot_table = df_subset4.pivot(index="n1", columns="n2", values="Profit")
    plt.figure(figsize=(8, 6))
    sns.heatmap(pivot_table, annot=True, fmt=".0f", cmap="YlGnBu")
    plt.title("Heatmap du Profit (t0=500, mu=0.85)")
    if save_figs:
        plt.savefig(f"{output_folder}/heatmap_profit.png", dpi=300)

def plot_tabou_results(file_, csv_folder="Dump/tabou", output_folder="Dump/graphs/tabou"):
    """
    Génère deux heatmaps à partir des résultats de la recherche taboue :
    - Profit en fonction de (tabu_size, num_neighbors)
    - Temps d'exécution en fonction de (tabu_size, num_neighbors)
    """
    csv_path = os.path.join(csv_folder, f"results_tabou_{file_}.csv")
    
    # Lire le fichier CSV en ignorant les lignes commençant par '#'
    df = pd.read_csv(csv_path, comment="#")
    
    # Créer les dossiers de sortie s'ils n'existent pas
    os.makedirs(output_folder, exist_ok=True)
    
    # --- Heatmap du Profit ---
    pivot_profit = df.pivot(index="Taille de la liste taboue", columns="Nombre de voisins", values="Profit")
    plt.figure(figsize=(8, 6))
    sns.heatmap(pivot_profit, annot=True, fmt=".0f", cmap="YlGnBu")
    plt.title("Profit - Tabou")
    plt.ylabel("Taille de la liste taboue")
    plt.xlabel("Nombre de voisins")
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, f"profit_tabou_{file_}.png"))
    plt.close()

    # --- Heatmap du Temps d'exécution ---
    pivot_time = df.pivot(index="Taille de la liste taboue", columns="Nombre de voisins", values="Temps d'exécution (s)")
    plt.figure(figsize=(8, 6))
    sns.heatmap(pivot_time, annot=True, fmt=".2f", cmap="OrRd")
    plt.title("Temps d'exécution - Tabou")
    plt.ylabel("Taille de la liste taboue")
    plt.xlabel("Nombre de voisins")
    plt.tight_layout()
    plt.savefig(os.path.join(output_folder, f"time_tabou_{file_}.png"))
    plt.close()

    print(f"Graphiques sauvegardés dans {output_folder}")