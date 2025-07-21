"""

"""
from tqdm import tqdm
import time

# Résolution du problème du sac à dos ou KP (Knapsack Problem) à  l'aide d'algorithme génétique
# import des librairies

import numpy as np #utilisation des calculs matriciels
#import pandas as pd #générer et lire les fichiers csv
import random as rd #génération de nombres aléatoires
from random import randint # génération des nombres aléatoires  
import matplotlib.pyplot as plt


# Données du problème générées aléatoirement
nombre_objets = 10   #Le nombre d'objets
capacite_max = 30    #La capacité du sac

#paramètres de l'algorithme génétique
nbr_generations = 100 # nombre de générations

ID_objets = np.arange(0, nombre_objets) #ID des objets à  mettre dans le sac de 1 à  10
poids = np.random.randint(1, 15, size=nombre_objets) # Poids des objets générés aléatoirement entre 1kg et 15kg
valeur = np.random.randint(50, 350, size=nombre_objets) # Valeurs des objets générées aléatoirement entre 50€ et 350€

#affichage des objets: Une instance aléatoire du problème Knapsack
print('La liste des objet est la suivante :')
print('ID_objet   Poids   Valeur')
for i in range(ID_objets.shape[0]):
    print(f'{ID_objets[i]} \t {poids[i]} \t {valeur[i]}')
print()


# Créer la population initiale
solutions_par_pop = 8 #la taille de la population 
pop_size = (solutions_par_pop, ID_objets.shape[0])
population_initiale = np.random.randint(2, size = pop_size)
population_initiale = population_initiale.astype(int)

print(f'Taille de la population: {pop_size}')
print(f'Population Initiale: \n{population_initiale}')

# Renvoie la liste des fitness de chaque individu de la population
def cal_fitness(poids, valeur, population, capacite):
    fitness = np.empty(population.shape[0])

    for i in range(population.shape[0]):
        S1 = np.sum(population[i] * valeur)
        S2 = np.sum(population[i] * poids)

        if S2 <= capacite:
            fitness[i] = S1
        else:
            fitness[i] = 0

    return fitness.astype(int)

# Renvoie la liste des parents sélectionnés pour générer des petits
def selection(fitness, nbr_parents, population):
    fitness = list(fitness)
    parents = np.empty((nbr_parents, population.shape[1]))

    # Ici on va analyser tous les individus et on va mettre dans le tableau parents ceux avec la meilleure fitness, en prenant a chaque iteration celui
    # avec la meilleure fitness et en changeant sa fitness à -9999 pour pas le reprendre à l'itération suivante
    for i in range(nbr_parents):
        indice_max_fitness = np.where(fitness == np.max(fitness))
        parents[i,:] = population[indice_max_fitness[0][0], :]
        fitness[indice_max_fitness[0][0]] = -999999

    return parents


def croisement(parents, nbr_enfants):
    enfants = np.empty((nbr_enfants, parents.shape[1]))
    point_de_croisement = int(parents.shape[1]/2) #croisement au milieu
    taux_de_croisement = 0.8
    i = 0

    while (i < nbr_enfants): #parents.shape[0]
        indice_parent1 = i%parents.shape[0]
        indice_parent2 = (i+1)%parents.shape[0]
        x = rd.random()
        if x > taux_de_croisement: # probabilité de parents stériles
            continue
        indice_parent1 = i%parents.shape[0]
        indice_parent2 = (i+1)%parents.shape[0]
        enfants[i,0:point_de_croisement] = parents[indice_parent1,0:point_de_croisement]
        enfants[i,point_de_croisement:] = parents[indice_parent2,point_de_croisement:]

        enfants[i] = modification_solution(enfants[i])

        i+=1

    return enfants

# La mutation consiste à  inverser le bit
def mutation(enfants):
    mutants = np.empty((enfants.shape))
    taux_mutation = 0.5
    for i in range(mutants.shape[0]):
        random_valeur = rd.random()
        mutants[i,:] = enfants[i,:]
        if random_valeur > taux_mutation:
            continue
        int_random_valeur = randint(0,enfants.shape[1]-1) #choisir aléatoirement le bit à inverser   
        if mutants[i,int_random_valeur] == 0:
            mutants[i,int_random_valeur] = 1
        else:
            mutants[i,int_random_valeur] = 0
    return mutants  


def does_it_fit(solution):
    poids_total_solution = 0
    for i in range(len(solution)):
        if solution[i] == 1:
            poids_total_solution = poids_total_solution + poids[i]
    if poids_total_solution > capacite_max:
        return False
    else:
        return True

def modification_solution(solution):
    if does_it_fit(solution):
        return solution
    
    # Si la solution ne rentre pas dans le sac, on va aléatoirement ne plus prendre un élément
    poids_temp = 0
    # Générer 10 nombres aléatoires distincts entre 0 et 10
    nombres_aleatoires = np.random.choice(range(len(solution)), len(solution), replace=False)
    for i in nombres_aleatoires:
        if solution[i] == 1:
            poids_temp = poids_temp + poids[i]

            if poids_temp > capacite_max:
                solution[i] ==0

    return solution


def optimize(poids, valeur, population, pop_size, nbr_generations, capacite):
    sol_opt, historique_fitness = [], []
    nbr_parents = pop_size[0]//2
    nbr_enfants = pop_size[0] - nbr_parents 
    for _ in range(nbr_generations):
        fitness = cal_fitness(poids, valeur, population, capacite)
        historique_fitness.append(fitness)
        parents = selection(fitness, nbr_parents, population)
        enfants = croisement(parents, nbr_enfants)
        mutants = mutation(enfants)
        population[0:parents.shape[0], :] = parents
        population[parents.shape[0]:, :] = mutants

    print(f'Voici la dernière génération de la population: \n{population}\n') 
    fitness_derniere_generation = cal_fitness(poids, valeur, population, capacite)      
    print(f'Fitness de la dernière génération: \n{fitness_derniere_generation}\n')
    max_fitness = np.where(fitness_derniere_generation == np.max(fitness_derniere_generation))
    sol_opt.append(population[max_fitness[0][0],:])

    return sol_opt, historique_fitness



sol_opt, historique_fitness = optimize(poids, valeur, population_initiale, pop_size, nbr_generations, capacite_max)


#affichage du résultat
print('La solution optimale est:')
print('objets n°', [i for i, j in enumerate(sol_opt[0]) if j!=0])


print(f'Avec une valeur de {np.amax(historique_fitness)} € et un poids de {np.sum(sol_opt * poids)} kg')
print('Les objets qui maximisent la valeur contenue dans le sac sans le déchirer :')
objets_selectionnes = ID_objets * sol_opt

for i in range(objets_selectionnes.shape[1]):
    if ((sol_opt[0][i]==1)): 
        print(f'{objets_selectionnes[0][i]}')


historique_fitness_moyenne = [np.mean(fitness) for fitness in historique_fitness]
historique_fitness_max = [np.max(fitness) for fitness in historique_fitness]


plt.plot(list(range(nbr_generations)), historique_fitness_moyenne, label='Valeurs moyennes')
plt.plot(list(range(nbr_generations)), historique_fitness_max, label='Valeur maximale')
plt.legend()
plt.title('Evolution de la Fitness à travers les générations en Euros')
plt.xlabel('Générations')
plt.ylabel('Fitness')
plt.show()