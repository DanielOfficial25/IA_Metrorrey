import numpy as np
import heapq

np.set_printoptions(threshold=np.inf)

N_estaciones = 41

# Diccionario para obtener el índice de la estación a partir del nombre
estacion_index = {"Talleres": 0,
                  "San Bernabé": 1,
                  "Unidad Modelo": 2,
                  "Aztlán": 3,
                  "Penitenciaría": 4,
                  "Alfonso Reyes": 5,
                  "Mitras": 6,
                  "Simón Bolívar": 7,
                  "Hospital": 8,
                  "Edison": 9,
                  "Central": 10,
                  "Cuauhtémoc (Linea 1)": 11,
                  "Del Golfo": 12,
                  "Félix U. Gómez (Linea 1)": 13,
                  "Parque Fundidora": 14,
                  "Y Griega": 15,
                  "Eloy Cavazos": 16,
                  "Lerdo de Tejada": 17,
                  "Exposición": 18,
                  "Sendero": 19,
                  "Santiago Tapia": 20,
                  "San Nicolás": 21,
                  "Anáhuac": 22,
                  "Universidad": 23,
                  "Niños Héroes": 24,
                  "Regina": 25,
                  "General Anaya": 26,
                  "Cuauhtémoc (Linea 2)": 27,
                  "Alameda": 28,
                  "Fundadores": 29,
                  "Padre Mier": 30,
                  "General Ignacio Zaragoza (Linea 2)": 31,
                  "Hospital Metropolitano": 32,
                  "Los Ángeles": 33,
                  "Ruiz Cortines": 34,
                  "Colonia Moderna": 35,
                  "Metalúrgicos": 36,
                  "Félix U. Gómez (Linea 3)": 37,
                  "Colonia Obrera": 38,
                  "Santa Lucía": 39,
                  "General Ignacio Zaragoza (Linea 3)": 40,
                  }

#Diccionario para obtener el nombre de la estación a partir del índice
index_estacion = {v: k for k, v in estacion_index.items()}

class Graph:
   def __init__(self, graph: dict = {}):
       self.graph = graph

   def add_edge(self, node1, node2, weight):
       if node1 not in self.graph:
           self.graph[node1] = {}
       self.graph[node1][node2] = weight

#Crear un grafo con las estaciones y sus conexiones
graph = Graph()

#0 Talleres
graph.add_edge(0, 1, 2)

#1 San Bernabé
graph.add_edge(1, 0, 2)
graph.add_edge(1, 2, 2)

#2 Unidad Modelo
graph.add_edge(2, 1, 2)
graph.add_edge(2, 3, 2)

#3 Aztlán
graph.add_edge(3, 2, 2)
graph.add_edge(3, 4, 2)

#4 Penitenciaría
graph.add_edge(4, 3, 2)
graph.add_edge(4, 5, 2)

#5 Alfonso Reyes
graph.add_edge(5, 4, 2)
graph.add_edge(5, 6, 2)

#6 Mitras
graph.add_edge(6, 5, 2)
graph.add_edge(6, 7, 2)

#7 Simón Bolívar
graph.add_edge(7, 6, 2)
graph.add_edge(7, 8, 2)

#8 Hospital
graph.add_edge(8, 7, 2)
graph.add_edge(8, 9, 2)

#9 Edison
graph.add_edge(9, 8, 2)
graph.add_edge(9, 10, 2)

#10 Central
graph.add_edge(10, 9, 2)
graph.add_edge(10, 11, 2)

#11 Cuauhtémoc (Linea 1)
graph.add_edge(11, 10, 2)
graph.add_edge(11, 12, 2)
graph.add_edge(11, 27, 5)

#12 Del Golfo
graph.add_edge(12, 11, 2)
graph.add_edge(12, 13, 2)

#13 Félix U. Gómez (Linea 1)
graph.add_edge(13, 12, 2)
graph.add_edge(13, 14, 2)
graph.add_edge(13, 37, 5)

#14 Parque Fundidora
graph.add_edge(14, 13, 2)
graph.add_edge(14, 15, 2)

#15 Y Griega
graph.add_edge(15, 14, 2)
graph.add_edge(15, 16, 2)

#16 Eloy Cavazos
graph.add_edge(16, 15, 2)
graph.add_edge(16, 17, 2)

#17 Lerdo de Tejada
graph.add_edge(17, 16, 2)
graph.add_edge(17, 18, 2)

#18 Exposición
graph.add_edge(18, 17, 2)

#19 Sendero
graph.add_edge(19, 20, 1)

#20 Santiago Tapia
graph.add_edge(20, 19, 1)
graph.add_edge(20, 21, 2)

#21 San Nicolás
graph.add_edge(21, 20, 2)
graph.add_edge(21, 22, 2)

#22 Anáhuac
graph.add_edge(22, 21, 2)
graph.add_edge(22, 23, 3)

#23 Universidad
graph.add_edge(23, 22, 3)
graph.add_edge(23, 24, 2)

#24 Niños Héroes
graph.add_edge(24, 23, 2)
graph.add_edge(24, 25, 2)

#25 Regina
graph.add_edge(25, 24, 2)
graph.add_edge(25, 26, 1)

#26 General Anaya
graph.add_edge(26, 25, 1)
graph.add_edge(26, 27, 2)

#27 Cuauhtémoc (Linea 2)
graph.add_edge(27, 26, 2)
graph.add_edge(27, 28, 2)
graph.add_edge(27, 11, 5)

#28 Alameda
graph.add_edge(28, 27, 2)
graph.add_edge(28, 29, 1)

#29 Fundadores
graph.add_edge(29, 28, 1)
graph.add_edge(29, 30, 1)

#30 Padre Mier
graph.add_edge(30, 29, 1)
graph.add_edge(30, 31, 2)

#31 General Ignacio Zaragoza (Linea 2)
graph.add_edge(31, 30, 2)
graph.add_edge(31, 40, 5)

#32 Hospital Metropolitano
graph.add_edge(32, 33, 2)

#33 Los Ángeles
graph.add_edge(33, 32, 2)
graph.add_edge(33, 34, 2)

#34 Ruiz Cortines
graph.add_edge(34, 33, 2)
graph.add_edge(34, 35, 1)

#35 Colonia Moderna
graph.add_edge(35, 34, 1)
graph.add_edge(35, 36, 2)

#36 Metalúrgicos
graph.add_edge(36, 35, 2)
graph.add_edge(36, 37, 2)

#37 Félix U. Gómez (Linea 3)
graph.add_edge(37, 36, 2)
graph.add_edge(37, 38, 2)
graph.add_edge(37, 13, 5)

#38 Colonia Obrera
graph.add_edge(38, 37, 2)
graph.add_edge(38, 39, 2)

#39 Santa Lucía
graph.add_edge(39, 38, 2)
graph.add_edge(39, 40, 2)

#40 General Ignacio Zaragoza (Linea 3)
graph.add_edge(40, 39, 2)
graph.add_edge(40, 31, 5)

#Matriz de adyacencias
matriz_Adyacencia = np.zeros((N_estaciones, N_estaciones), dtype=int)
for node1, edges in graph.graph.items():
    for node2 in edges:
        matriz_Adyacencia[node1][node2] = 1
#print(matriz_Adyacencia)

#Matriz de heuristica, usando Dijkstra
matriz_Heuristica = np.zeros((N_estaciones, N_estaciones), dtype=int)

for inicio in range(N_estaciones):

    #Diccionario donde todas las estaciones comienzan con una distancia de 90
    distancias = {i: int(90) for i in range(N_estaciones)}
    distancias[inicio] = 0
    #Lista que guarda la distancia y la estación que se va a revisar
    cola = [(0, inicio)]

    while cola:
        distancia_actual, nodo = heapq.heappop(cola)

        #Comprobar si ya existe una distancia menor para esa estación
        if distancia_actual > distancias[nodo]:
            continue

        #Revisar todas las estaciones que están conectadas con la estación actual
        for adyacente, peso in graph.graph.get(nodo, {}).items():
            nueva_distancia = distancia_actual + peso
            if nueva_distancia < distancias[adyacente]:
                distancias[adyacente] = nueva_distancia
                heapq.heappush(cola, (nueva_distancia, adyacente))

    for destino in range(N_estaciones):
        matriz_Heuristica[inicio][destino] = distancias[destino]

#print(matriz_Heuristica)

# Devuelve las estaciones conectadas de la estacion dada
def adyacente(estacion):
    return list(graph.graph.get(estacion, {}).keys())

# Busca el camino mas corto desde start hasta final aplicando A*.
def buscar_camino(start, final):
    if start == final:
        return [start]

    g_score = {start: 0}
    came_from = {}
    abiertos = [(matriz_Heuristica[start][final], 0, start)]
    cerrados = set()

    while abiertos:
        _, g_actual, nodo_actual = heapq.heappop(abiertos)

        if nodo_actual in cerrados:
            continue
        if g_actual != g_score[nodo_actual]:
            continue
        if nodo_actual == final:
            camino = [final]
            while camino[-1] in came_from:
                camino.append(came_from[camino[-1]])
            camino.reverse()
            return camino

        cerrados.add(nodo_actual)

        for vecino, peso in graph.graph.get(nodo_actual, {}).items():
            if vecino in cerrados:
                continue

            nuevo_g = g_actual + peso
            if nuevo_g < g_score.get(vecino, 999999):
                g_score[vecino] = nuevo_g
                came_from[vecino] = nodo_actual
                nuevo_f = nuevo_g + matriz_Heuristica[vecino][final]
                heapq.heappush(abiertos, (nuevo_f, nuevo_g, vecino))

    return None

def index_estacionf(camino):
    estaciones = []
    for i in camino:
        estaciones.append(index_estacion[i])
    return estaciones

def tiempo_camino(camino_indices):
    #Recibe una lista de índices (lo que devuelve buscar_camino) y suma el tiempo de cada tramo.
    if camino_indices is None:
        return None

    tiempo_total = 0
    for i in range(len(camino_indices) - 1):
        u = camino_indices[i]
        v = camino_indices[i + 1]
        tiempo_total += graph.graph[u][v]
    return tiempo_total

#origen = estacion_index["Talleres"]
#destino = estacion_index["Metalúrgicos"]

#camino = buscar_camino(origen, destino)
#print(camino)