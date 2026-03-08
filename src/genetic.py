import csv
import os
import random
import seaborn as sns
import time
import pandas as pd

from matplotlib import pyplot as plt
from utils import valeur_kna, generate_initial_solution, print_solution

def corriger_solution(solution, items, capacite):
    """Corrige une solution en retirant des objets jusqu'à ce que le poids soit acceptable."""
    poids, _ = valeur_kna(solution, items)
    while poids > capacite:
        # Trouver un objet sélectionné au hasard et le retirer
        indices_objets_selectionnes = [i for i, val in enumerate(solution) if val == 1]
        if not indices_objets_selectionnes:
            break  # Aucun objet sélectionné
        index_a_retirer = random.choice(indices_objets_selectionnes)
        solution[index_a_retirer] = 0
        poids, _ = valeur_kna(solution, items)
    return solution

def initialiser_population(taille_population, objets, capacite):
    """Initialise la population avec des solutions aléatoires."""
    return [generate_initial_solution(objets, capacite) for _ in range(taille_population)]

def calculer_fitness(solution, objets, capacite):
    """Calcule la fitness d'une solution (profit si la solution est valide, sinon 0)."""
    poids, profit = valeur_kna(solution, objets)
    return profit if poids <= capacite else 0  # Pénalisation des solutions non valides

def selection_roulette(population, fitness_scores):
    """Sélectionne une solution en utilisant la roue de la roulette proportionnelle à la fitness."""
    # Ignorer les solutions non valides (fitness = 0)
    population_valide = [ind for ind, score in zip(population, fitness_scores) if score > 0]
    scores_valides = [score for score in fitness_scores if score > 0]
    
    if not population_valide:
        return random.choice(population)  # Toutes les solutions sont non valides
    
    total_fitness = sum(scores_valides)
    pick = random.uniform(0, total_fitness)
    current = 0
    for i, fitness in enumerate(scores_valides):
        current += fitness
        if current > pick:
            return population_valide[i]

def croisement(parent1, parent2):
    """Effectue un croisement en un point entre deux parents."""
    point = random.randint(1, len(parent1) - 1)
    enfant1 = parent1[:point] + parent2[point:]
    enfant2 = parent2[:point] + parent1[point:]

    return enfant1, enfant2

def mutation(solution, items, capacite, taux_mutation=0.01):
    """Applique une mutation à une solution en inversant des bits avec une probabilité donnée."""
    solution_mutee = solution.copy()
    poids_total, _ = valeur_kna(solution_mutee, items)
    
    for i in range(len(solution_mutee)):
        if random.random() < taux_mutation:
            # Simuler l'effet de la mutation
            nouveau_poids = poids_total + (items[i]['weight'] if solution_mutee[i] == 0 else -items[i]['weight'])
            if nouveau_poids <= capacite:
                solution_mutee[i] = 1 - solution_mutee[i]
                poids_total = nouveau_poids
    
    return solution_mutee

def algorithme_genetique(items, capacite, taille_population=50, generations=100, taux_mutation=0.01):
    """Algorithme génétique pour résoudre le problème du sac à dos."""
    start_time = time.time()
    
    # Initialisation de la population
    population = initialiser_population(taille_population, items, capacite)
    
    meilleure_solution = None
    meilleure_fitness = 0
    fitness_history = []  # Pour enregistrer l'évolution de la fitness
    
    for generation in range(generations):
        # Évaluation de la fitness pour chaque individu
        fitness_scores = [calculer_fitness(ind, items, capacite) for ind in population]
        
        # Mise à jour de la meilleure solution
        for i, score in enumerate(fitness_scores):
            poids, _ = valeur_kna(population[i], items)
            if score > meilleure_fitness and poids <= capacite:
                meilleure_fitness = score
                meilleure_solution = population[i]
        
        # Enregistrer la meilleure fitness de la génération
        fitness_history.append(meilleure_fitness)
        
        # Afficher les objets sélectionnés dans la meilleure solution
        selected_items = [i + 1 for i, val in enumerate(meilleure_solution) if val == 1]
        print(f"\033[93mGénération {generation + 1}\033[0m: Meilleure fitness = {meilleure_fitness}")
        print(f"Objets sélectionnés : {selected_items}")
        
        # Sélection, croisement et mutation pour créer une nouvelle population
        nouvelle_population = [meilleure_solution]  # Élitisme : conserver la meilleure solution
        while len(nouvelle_population) < taille_population:
            parent1 = selection_roulette(population, fitness_scores)
            parent2 = selection_roulette(population, fitness_scores)
            enfant1, enfant2 = croisement(parent1, parent2)
            enfant1 = corriger_solution(enfant1, items, capacite)
            enfant2 = corriger_solution(enfant2, items, capacite)
            nouvelle_population.append(mutation(enfant1, items, capacite, taux_mutation))
            if len(nouvelle_population) < taille_population:
                nouvelle_population.append(mutation(enfant2, items, capacite, taux_mutation))
        
        # Mettre à jour la population
        population = nouvelle_population
    
    temps_execution = time.time() - start_time
    
    print("\n--- Résultat final ---")
    print("Meilleure solution trouvée :")
    print_solution(meilleure_solution, meilleure_fitness)
    print("Temps d'exécution : ", round(temps_execution, 2), "secondes")
    
    # Print poids et profit de solution finale 
    poids, profit = valeur_kna(meilleure_solution, items)
    print(f"Poids = {poids} | Profit = {profit}")
    
    return meilleure_solution, meilleure_fitness, round(temps_execution, 2), fitness_history

def test_genetic_series(objets, capacite, taux_remplissage, population_sizes, generations_list, mutation_rates, n_runs, file_prefix):
    """
    Lance une série de tests de l'algorithme génétique en faisant varier les paramètres.
    """

    results_csv = []
    
    for taille_pop in population_sizes:
        for gen in generations_list:
            for taux_mut in mutation_rates:
                profits = []
                times = []

                print(f"\n Test : remplissage {taux_remplissage*100:.0f}%, pop={taille_pop}, gen={gen}, mut={taux_mut}")
                
                for i in range(n_runs):
                    
                    
                    sol, fitness, exec_time, fitness_history = algorithme_genetique(
                        objets, capacite,
                        taille_population=taille_pop,
                        generations=gen,
                        taux_mutation=taux_mut
                    )
                    
                    profits.append(fitness)
                    times.append(exec_time)

                profit_moy = round(sum(profits) / n_runs, 2)
                time_moy = round(sum(times) / n_runs, 2)
                
                results_csv.append([taux_remplissage, taille_pop, gen, taux_mut, profit_moy, time_moy])

    # Sauvegarde CSV
    file_name = f"{file_prefix}_genetic_tests.csv"
    path = "Dump/genetic/"
    if not os.path.exists(path):
        os.makedirs(path)
    
    with open(os.path.join(path, file_name), "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Taux_remplissage", "Population", "Generations", "Mutation", "Profit_moyen", "Temps_moyen"])
        writer.writerows(results_csv)
    
    print(f"\n Résultats sauvegardés dans : Dump/genetic/{file_name}")

    # Juste après avoir sauvegardé le CSV :
    print(f"\n Résultats sauvegardés dans : {os.path.join(path, file_name)}")

    # Génération automatique de la heatmap (profit)
    analyze_genetic_results_from_csv(os.path.join(path, file_name), save_fig=True)

    

def analyze_genetic_results_from_csv(csv_path, save_fig=True, output_folder="Dump/graphs/genetic"):
    """
    Analyse complète à partir d’un fichier CSV de résultats génétiques :
    - Génère une heatmap par taux de mutation
    - Génère les boxplots des profits moyens
    - Fait une analyse de sensibilité au taux de mutation
    """
    df = pd.read_csv(csv_path)
    
    if not all(col in df.columns for col in ["Mutation", "Population", "Generations", "Profit_moyen"]):
        print(" Le fichier ne contient pas les colonnes nécessaires.")
        return

    # 1. Heatmap du Profit moyen pour chaque taux de mutation
    mutations_uniques = sorted(df["Mutation"].unique())
    base_name = os.path.splitext(os.path.basename(csv_path))[0]

    for mut in mutations_uniques:
        df_mut = df[df["Mutation"] == mut]
        pivot = df_mut.pivot(index="Population", columns="Generations", values="Profit_moyen")
        plt.figure(figsize=(8, 6))
        sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlGnBu")
        plt.title(f"Profit moyen (mutation={mut})")
        plt.xlabel("Générations")
        plt.ylabel("Taille de population")
        if save_fig:
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
            path = os.path.join(output_folder, f"{base_name}_heatmap_mut{mut}.png")
            plt.savefig(path)
            print(f" Heatmap sauvegardée : {path}")
        plt.show()

    # 2. Heatmap du Temps d'exécution moyen 
    pivot_time = df.pivot_table(index="Population", columns="Generations", values="Temps_moyen", aggfunc='mean')
    plt.figure(figsize=(8, 6))
    sns.heatmap(pivot_time, annot=True, fmt=".1f", cmap="YlOrRd")
    plt.title("Temps d'exécution moyen (tous taux de mutation confondus)")
    plt.xlabel("Nombre de générations")
    plt.ylabel("Taille de population")
    if save_fig:
        path = os.path.join(output_folder, f"{base_name}_heatmap_global_time.png")
        plt.savefig(path)
        print(f" Heatmap temps globale sauvegardée : {path}")
    plt.show()

    # 3. Boxplots des profits moyens par configuration
    df["Config"] = df.apply(lambda row: f"Pop {row['Population']} - Gen {row['Generations']}", axis=1)
    plt.figure(figsize=(10, 6))
    sns.boxplot(x="Config", y="Profit_moyen", data=df)
    plt.title("Distribution des profits moyens selon les configurations")
    plt.xlabel("Configuration")
    plt.ylabel("Profit moyen")
    plt.xticks(rotation=45)
    plt.grid(True)
    if save_fig:
        path = os.path.join(output_folder, f"{base_name}_profit_boxplot.png")
        plt.savefig(path)
        print(f"Boxplot sauvegardé : {path}")
    plt.show()

    # 3. Sensibilité au taux de mutation
    plt.figure(figsize=(8, 6))
    sns.boxplot(x="Mutation", y="Profit_moyen", data=df)
    plt.title("Sensibilité au taux de mutation")
    plt.xlabel("Taux de mutation")
    plt.ylabel("Profit moyen")
    plt.grid(True)
    if save_fig:
        path = os.path.join(output_folder, f"{base_name}_mutation_sensitivity.png")
        plt.savefig(path)
        print(f" Analyse mutation sauvegardée : {path}")
    plt.show()