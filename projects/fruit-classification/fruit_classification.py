# -*- coding: utf-8 -*-
# Spyder: ejecutar el archivo completo o las celdas en orden.
# # Clasificación de frutas y simulación por clase
# **Abdelnaïm Hamidi · Aprendizaje supervisado**
# 
# Comparo seis algoritmos e investigo si conservar las relaciones entre las medidas mejora la clasificación. Hay doce configuraciones en total. Las secciones 1 a 4 reproducen el estudio inicial, la sección 5 compara los dos generadores y las siguientes evalúan sus efectos.
# 
# ## 1. Carga de datos
# Las 59 filas de fruit_data_with_colors.txt están incluidas. Ejecutar en orden con pandas, NumPy, Seaborn, Matplotlib y scikit-learn.
# %% Bloque 1 
# Importamos las herramientas y fijamos la semilla para reproducir el experimento.
from io import StringIO
import seaborn as sns
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, f1_score, accuracy_score, ConfusionMatrixDisplay

RANDOM_STATE = 42
N_SINTETICOS = 10_000

# %% Bloque 2 
# Leemos la tabla original separada por tabuladores.
datos = """fruit_label	fruit_name	fruit_subtype	mass	width	height	color_score
1	apple	granny_smith	192	8.4	7.3	0.55
1	apple	granny_smith	180	8.0	6.8	0.59
1	apple	granny_smith	176	7.4	7.2	0.60
2	mandarin	mandarin	86 	6.2	4.7	0.80
2	mandarin	mandarin	84 	6.0	4.6	0.79
2	mandarin	mandarin	80 	5.8	4.3	0.77
2	mandarin	mandarin	80 	5.9 	4.3	0.81
2	mandarin	mandarin	76	5.8	4.0	0.81
1	apple	braeburn	178	7.1	7.8	0.92
1	apple	braeburn	172	7.4	7.0	0.89
1	apple	braeburn	166	6.9	7.3	0.93
1	apple	braeburn	172	7.1	7.6	0.92
1	apple	braeburn	154	7.0	7.1	0.88
1	apple	golden_delicious	164	7.3	7.7	0.70
1	apple	golden_delicious	152	7.6	7.3	0.69
1	apple	golden_delicious	156	7.7	7.1	0.69
1	apple	golden_delicious	156	7.6	7.5	0.67
1	apple	golden_delicious	168	7.5	7.6	0.73
1	apple	cripps_pink	162	7.5	7.1	0.83
1	apple	cripps_pink	162	7.4	7.2	0.85
1	apple	cripps_pink	160	7.5	7.5	0.86
1	apple	cripps_pink	156	7.4	7.4	0.84
1	apple	cripps_pink	140	7.3	7.1	0.87
1	apple	cripps_pink	170	7.6	7.9	0.88
3	orange	spanish_jumbo	342	9.0	9.4	0.75
3	orange	spanish_jumbo	356	9.2	9.2	0.75
3	orange	spanish_jumbo	362	9.6	9.2	0.74
3	orange	selected_seconds	204	7.5	9.2	0.77
3	orange	selected_seconds	140	6.7	7.1	0.72
3	orange	selected_seconds	160	7.0	7.4	0.81
3	orange	selected_seconds	158	7.1	7.5	0.79
3	orange	selected_seconds	210	7.8	8.0	0.82
3	orange	selected_seconds	164	7.2	7.0	0.80
3	orange	turkey_navel	190	7.5	8.1	0.74
3	orange	turkey_navel	142	7.6	7.8	0.75
3	orange	turkey_navel	150	7.1	7.9	0.75
3	orange	turkey_navel	160	7.1	7.6	0.76
3	orange	turkey_navel	154	7.3	7.3	0.79
3	orange	turkey_navel	158	7.2	7.8	0.77
3	orange	turkey_navel	144	6.8	7.4	0.75
3	orange	turkey_navel	154	7.1	7.5	0.78
3	orange	turkey_navel	180	7.6	8.2	0.79
3	orange	turkey_navel	154	7.2	7.2	0.82
4	lemon	spanish_belsan	194	7.2	10.3	0.70
4	lemon	spanish_belsan	200	7.3	10.5	0.72
4	lemon	spanish_belsan	186	7.2	9.2	0.72
4	lemon	spanish_belsan	216	7.3	10.2	0.71
4	lemon	spanish_belsan	196	7.3	9.7	0.72
4	lemon	spanish_belsan	174	7.3	10.1	0.72
4	lemon	unknown	132	5.8	8.7	0.73
4	lemon	unknown	130	6.0	8.2	0.71
4	lemon	unknown	116	6.0	7.5	0.72
4	lemon	unknown	118	5.9	8.0	0.72
4	lemon	unknown	120	6.0	8.4	0.74
4	lemon	unknown	116	6.1	8.5	0.71
4	lemon	unknown	116	6.3	7.7	0.72
4	lemon	unknown	116	5.9	8.1	0.73
4	lemon	unknown	152	6.5	8.5	0.72
4	lemon	unknown	118	6.1	8.1	0.70"""
df = pd.read_csv(StringIO(datos), sep="\t")
print(df.head().to_string(index=False))

# **Lectura de la tabla.** Cada fila representa un fruto. Vamos a predecir `fruit_name` a partir de cuatro medidas. Excluimos `fruit_label` y `fruit_subtype` porque el código y la variedad revelarían la respuesta.
# 
# ## 2. Análisis exploratorio (EDA)
# ### 2.1. Tamaño y valores nulos
# %% Bloque 3 
# Separamos las variables explicativas y la clase que queremos predecir.
X = df[['mass', 'width', 'height', 'color_score']]
y = df['fruit_name']
print('Filas y columnas', df.shape)
print(df.isna().sum())

# **Interpretación.** Las 59 filas tienen las siete columnas completas. No hace falta eliminar observaciones ni rellenar valores ausentes.
# 
# ### 2.2. Número de frutos por clase
# %% Bloque 4 
# Contamos los frutos y calculamos su porcentaje en la muestra.
print(pd.DataFrame({'Frutos': y.value_counts(),
                    'Porcentaje': (100 * y.value_counts(normalize=True)).round(1)}))

# %% Bloque 5 
# Una barra por clase. El número sobre cada barra indica su tamaño.
sns.set_theme(style='whitegrid', font_scale=0.95)
ax = sns.countplot(x=y, order=y.value_counts().index, color='#20877d')
ax.bar_label(ax.containers[0])
ax.set(xlabel='Fruta', ylabel='Número de frutos', title='Distribución de las 59 frutas', ylim=(0,22))
plt.show()

# **Interpretación.** Hay 19 manzanas, 19 naranjas, 16 limones y solo 5 mandarinas. Las mandarinas representan el 8,5 % de la muestra. Por eso revisaremos los aciertos por clase además de la accuracy global.
# 
# ### 2.3. Estadísticos descriptivos
# %% Bloque 6 
# Comparamos los valores centrales y los extremos de cada medida.
print(X.describe().round(2))

# **Interpretación.** La mediana de la masa es 158 y el máximo llega a 362. Vamos a comprobar si hay otros valores alejados del grupo central.
# 
# ### 2.4. Diagramas de caja
# La línea central es la mediana. La caja contiene el 50 % central de los datos. Los puntos fuera de los bigotes merecen una revisión.
# %% Bloque 7 
# Cada medida tiene su propia escala.
fig, ejes = plt.subplots(2, 2, figsize=(9, 4))
for eje, variable in zip(ejes.flat, X.columns):
    sns.boxplot(x=X[variable], ax=eje, color='#81c6b8')
plt.tight_layout()
plt.show()

# Revisamos qué frutos tienen una masa superior al límite del bigote.
q1, q3 = X['mass'].quantile([0.25, 0.75])
limite = q3 + 1.5 * (q3 - q1)
print(df.loc[X['mass'] > limite, ['fruit_name', 'mass', 'width']])

# **Interpretación.** Las masas por encima de 232,5 corresponden a naranjas. También son frutos anchos. Conservamos estos casos porque el gráfico por sí solo no demuestra un error de medida.
# 
# ### 2.5. Histogramas individuales
# %% Bloque 8 
# Agrupamos cada medida en 12 intervalos para ver su distribución.
X.hist(bins=12, figsize=(9, 5), color='#26798b', edgecolor='white')
plt.tight_layout()
plt.show()

# **Interpretación.** La distribución de la masa tiene una cola hacia los valores altos. La altura presenta un pequeño grupo por debajo de 5. Una sola distribución normal por variable podría representar mal estos grupos.
# 
# ### 2.6. Matriz de dispersión de pandas
# %% Bloque 9 
# Observamos las relaciones globales sin separar las clases.
pd.plotting.scatter_matrix(X, figsize=(8, 8), alpha=0.65, color='#216878', diagonal='hist')
plt.tight_layout()
plt.show()

# **Interpretación.** La nube de masa y anchura asciende de izquierda a derecha. Los puntos más alejados podrían influir en la correlación. Añadimos el color de la clase para identificar cada grupo.
# 
# ### 2.7. Pairplot de Seaborn
# Cada punto representa un fruto. La diagonal muestra histogramas por clase.
# %% Bloque 10 
# Usamos un color por clase y evitamos repetir los mismos gráficos.
sns.pairplot(df, vars=list(X.columns), hue='fruit_name', corner=True,
             diag_kind='hist', height=2.4, palette='colorblind',
             plot_kws={'s': 42, 'alpha': 0.8})
plt.show()

# **Interpretación.** Las mandarinas forman un grupo separado por su masa (76–86) y su altura (4,0–4,7). Los frutos más pesados son naranjas. En cambio, hay manzanas y naranjas con masas y anchuras similares. Para distinguirlas conviene observar también la altura y el color.
# 
# ### 2.8. Mapa de correlaciones
# %% Bloque 11 
# Medimos la relación lineal entre pares de variables.
plt.figure(figsize=(6, 4))
sns.heatmap(X.corr(), annot=True, fmt='.2f', cmap='coolwarm',
            center=0, vmin=-1, vmax=1, square=True)
plt.title('Correlaciones de Pearson')
plt.tight_layout()
plt.show()

# **Interpretación.** La masa está más relacionada con la anchura (r = 0,88) que con la altura (r = 0,61). El índice de color apenas se relaciona linealmente con la masa (r = −0,08). Aun así, podría ayudar a distinguir dos frutas de tamaño parecido.
# ## 3. División en entrenamiento y prueba
# Reservamos el 20 % para la evaluación. Con `stratify=y` mantenemos aproximadamente la proporción de cada fruta en ambos grupos.
# %% Bloque 12 
# Separamos las frutas reales antes de calcular los parámetros de simulación.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=RANDOM_STATE, stratify=y
)
print(pd.DataFrame({'Entrenamiento': y_train.value_counts(),
                    'Prueba': y_test.value_counts()}))

# **Interpretación.** Entrenamos con 47 frutos y reservamos 12 para la prueba final. Solo hay una mandarina en prueba y cuatro en entrenamiento. Usaremos cuatro particiones para que cada validación incluya una mandarina real.
# ## 4. Modelo inicial · Árbol de decisión
# Entrenamos primero un árbol solo con datos reales. Así podremos medir el efecto de la ampliación.
# %% Bloque 13 
# El árbol aprende reglas de corte sin necesidad de escalar las medidas.
base = DecisionTreeClassifier(random_state=RANDOM_STATE)
base.fit(X_train, y_train)
print('Profundidad', base.get_depth())
print('Número de hojas', base.get_n_leaves())

# **Interpretación.** La profundidad indica el número máximo de decisiones que recorre un fruto. Cada hoja devuelve una clase. Evaluaremos todos los modelos juntos al final para evitar elegir parámetros a partir del test.
# ### 4.1. Comparación de seis algoritmos y ajuste manual
# 
# | Algoritmo | ¿Cómo clasifica? |
# |---|---|
# | Árbol de decisión | Combina reglas sobre las medidas. Probamos también un límite manual de dos niveles. |
# | Regresión logística | Estima probabilidades para las cuatro clases. |
# | KNN | Votan los cinco vecinos más cercanos. |
# | LDA | Separa las clases con fronteras lineales y una covarianza común. |
# | Naive Bayes gaussiano | Modela cada medida por clase y supone independencia condicional. |
# | SVM | Busca una separación con margen entre clases. |
# 
# **Escalado.** MinMaxScaler lleva los valores del entrenamiento al intervalo [0, 1]. StandardScaler centra cada variable y la divide por su desviación típica. Así, la masa no domina las distancias por su escala. El árbol puede usar las medidas originales.
# 
# **Validación cruzada.** Dividimos los 47 frutos en cuatro grupos estratificados. Cada grupo sirve una vez para validar. Un pipeline aprende el escalado solo con los otros tres grupos.
# %% Bloque 14 
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import cross_val_score

# El escalado se ajusta dentro de cada partición, junto con el clasificador.
candidatos = {
    'Árbol': base,
    'Árbol (profundidad 2)': DecisionTreeClassifier(max_depth=2, random_state=42),
    'Regresión logística': make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)),
    'KNN': make_pipeline(MinMaxScaler(), KNeighborsClassifier(n_neighbors=5)),
    'LDA': LinearDiscriminantAnalysis(),
    'Naive Bayes': GaussianNB(),
    'SVM': make_pipeline(StandardScaler(), SVC())
}

# Cada modelo recibe las mismas cuatro particiones de entrenamiento.
cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=RANDOM_STATE)
puntuaciones = {}
for nombre, modelo in candidatos.items():
    puntuaciones[nombre] = cross_val_score(modelo, X_train, y_train, cv=cv, scoring='accuracy')

resumen = pd.DataFrame(puntuaciones, index=['CV1','CV2','CV3','CV4']).T
resumen['Media'] = resumen.mean(axis=1)
elegido = resumen['Media'].idxmax()
print(resumen.sort_values('Media', ascending=False).round(3).to_string())
print('Mejor media entre las configuraciones iniciales', elegido)

# **Interpretación.** KNN obtiene la mejor media inicial (85,42 %), seguido del SVM (83,33 %). KNN baja al 58,33 % en la tercera partición. Con pocos frutos, el resultado depende mucho de cuáles se reservan. Limitar manualmente el árbol a dos niveles reduce su media del 78,60 % al 65,91 %.
# 
# ### 4.2. Fronteras de decisión de KNN
# Para poder dibujar el plano entrenamos un KNN ilustrativo con dos medidas. El clasificador evaluado usa las cuatro.
# %% Bloque 15 
# Aprendemos las regiones de decisión con la anchura y la altura de entrenamiento.
from matplotlib.colors import ListedColormap
plano = X_train[['width', 'height']]
knn_2d = make_pipeline(MinMaxScaler(), KNeighborsClassifier(n_neighbors=5))
knn_2d.fit(plano, y_train)

# Predecimos una clase en cada punto de una cuadrícula.
xx, yy = np.meshgrid(np.linspace(5.5, 10, 160), np.linspace(3.5, 11, 160))
puntos = pd.DataFrame({'width': xx.ravel(), 'height': yy.ravel()})
clases = knn_2d.classes_
zonas = pd.Categorical(knn_2d.predict(puntos), categories=clases).codes.reshape(xx.shape)

# El fondo muestra la predicción y los puntos indican las clases reales.
colores = sns.color_palette('colorblind', 4)
plt.figure(figsize=(8, 5))
plt.pcolormesh(xx, yy, zonas, cmap=ListedColormap(colores), alpha=0.24, shading='auto')
sns.scatterplot(data=plano, x='width', y='height', hue=y_train, hue_order=clases,
                palette=colores, edgecolor='white', s=65)
plt.xlabel('Anchura')
plt.ylabel('Altura')
plt.title('KNN con cinco vecinos · Entrenamiento')
plt.show()

# **Interpretación.** Las mandarinas se concentran en la zona de menor altura. Las manzanas y las naranjas se solapan cerca del centro. Dos medidas no bastan para separar con claridad todos los ejemplos.
# ## 5. Aumento de datos según el ejercicio Iris
# Simulamos cada medida con una distribución normal ajustada al entrenamiento. Limitamos los valores al intervalo observado en cada columna. Esto evita valores extremos, aunque al generar las columnas por separado pueden aparecer combinaciones poco realistas.
# 
# Un SVM asigna una etiqueta provisional a cada fruta simulada. Estandarizamos las variables para que la masa, con valores mucho mayores, no domine las distancias del SVM.
# %% Bloque 16 
# Reutilizamos la misma función en cada partición de validación.
def aumentar(X_real, y_real):
    rng = np.random.default_rng(RANDOM_STATE)
    X_sim = pd.DataFrame()
    for columna in X_real.columns:
        valores = X_real[columna]
        muestras = rng.normal(valores.mean(), valores.std(), N_SINTETICOS)
        X_sim[columna] = np.clip(muestras, valores.min(), valores.max())

    # El SVM aprende solo de los frutos reales que recibe la función.
    svm = make_pipeline(StandardScaler(), SVC())
    svm.fit(X_real, y_real)
    y_sim = pd.Series(svm.predict(X_sim), name='fruit_name')
    return X_sim, y_sim

X_sim, y_sim = aumentar(X_train, y_train)
X_amp = pd.concat([X_train, X_sim], ignore_index=True)
y_amp = pd.concat([y_train, y_sim], ignore_index=True)
print('Filas de entrenamiento tras el aumento', len(X_amp))
print(pd.DataFrame({'Reales': y_train.value_counts(), 'Simulados': y_sim.value_counts()}))

# **Interpretación.** El SVM asigna la clase mandarina a 140 de los 10 000 ejemplos (1,4 %), frente a 4 de 47 frutos reales de entrenamiento (8,5 %). La simulación reduce el peso relativo de esta clase.
# 
# ### 5.1. ¿Se conserva la relación entre masa y anchura?
# %% Bloque 17 
# Comparamos las dos nubes de puntos con los mismos ejes.
fig, ejes = plt.subplots(1, 2, figsize=(10, 4), sharex=True, sharey=True)
for eje, datos_x, titulo in zip(ejes, [X_train, X_sim], ['Reales', 'Simulados']):
    r = datos_x['mass'].corr(datos_x['width'])
    print(titulo, round(r, 2))
    eje.scatter(datos_x['width'], datos_x['mass'], s=25 if len(datos_x)<100 else 5,
                alpha=0.8 if len(datos_x)<100 else 0.12)
    eje.set(title=f'{titulo} (r = {r:.2f})', xlabel='Anchura')
ejes[0].set_ylabel('Masa')
plt.tight_layout()
plt.show()

# **Interpretación.** En los datos reales, los frutos más anchos suelen pesar más. En la simulación se pierde esta relación porque cada columna se genera por separado. Un fruto simulado puede ser muy pesado y estrecho a la vez. Esta limitación puede afectar al árbol.
# 
# ### 5.2. Árbol con datos aumentados
# %% Bloque 18 
# Mantenemos los parámetros del árbol inicial para aislar el efecto del aumento.
ampliado = DecisionTreeClassifier(random_state=RANDOM_STATE)
ampliado.fit(X_amp, y_amp)
print('Profundidad', ampliado.get_depth())

# **Interpretación.** La profundidad sube de 4 a 19. El árbol toma más decisiones para reproducir las etiquetas del SVM. Comprobaremos si esa complejidad mejora los aciertos en fruta real.
# ### 5.3. Simulación normal multivariada por clase
# Para cada fruta calculo el vector de cuatro medias y la matriz de covarianzas. La diagonal contiene las varianzas. Los otros elementos indican cómo varían dos medidas juntas. Genero las cuatro características de una vez. La etiqueta corresponde al grupo de origen.
# 
# Solo hay cuatro mandarinas para entrenar y tres en las rondas internas. Para estabilizar la estimación reduzco las covarianzas fuera de la diagonal un 5 %, una elección fija sin optimizar. Conservo las proporciones de entrenamiento por redondeo y rechazo medidas no positivas o índices de color fuera de [0, 1]. La simulación aproxima los momentos, sin garantizar formas realistas ni reproducir todos los subtipos.
# %% Bloque 19 
# Cada clase conserva aproximadamente su proporción en el entrenamiento.
def simular_por_clase(X_real, y_real, semilla=RANDOM_STATE):
    rng = np.random.default_rng(semilla)
    cuotas = y_real.value_counts().sort_index() * N_SINTETICOS / len(y_real)
    cantidades = cuotas.astype(int)
    # Repartimos las filas que faltan por el método de los restos mayores.
    faltan = N_SINTETICOS - cantidades.sum()
    extras = (cuotas - cantidades).nlargest(faltan).index
    cantidades.loc[extras] += 1
    grupos = []
    for fruta, n in cantidades.items():
        grupo = X_real.loc[y_real == fruta]
        media = grupo.mean().to_numpy()
        cov = grupo.cov().to_numpy()
        # Regularización fija del 5 % hacia la diagonal por el tamaño muestral.
        cov_reg = 0.95 * cov + 0.05 * np.diag(np.diag(cov))
        # Descartamos medidas físicas no positivas e índices fuera de [0, 1].
        pendientes = int(n)
        while pendientes:
            muestra = rng.multivariate_normal(media, cov_reg, size=pendientes)
            lote = pd.DataFrame(muestra, columns=X_real.columns)
            valido = (lote[['mass','width','height']] > 0).all(axis=1)
            valido &= lote['color_score'].between(0, 1)
            grupos.append(lote.loc[valido].assign(fruit_name=fruta))
            pendientes -= int(valido.sum())
    datos = pd.concat(grupos, ignore_index=True)
    return datos[X_real.columns], datos['fruit_name']

X_multi, y_multi = simular_por_clase(X_train, y_train)
assert len(X_multi) == len(X_sim) == N_SINTETICOS
print(pd.DataFrame({'Reales': y_train.value_counts(), 'Independientes': y_sim.value_counts(),
                    'Multivariados': y_multi.value_counts()}))

# ### 5.4. ¿Qué relaciones se conservan?
# Uso la misma escala para los tres grupos. Los colores indican la clase observada, estimada por SVM o asignada al generar cada grupo.
# %% Bloque 20 
grupos = [('Reales', X_train, y_train), ('Independientes + SVM', X_sim, y_sim),
          ('Multivariados por clase', X_multi, y_multi)]
colores = dict(apple='#3266ad', lemon='#bf6500', mandarin='#8c4295', orange='#00816d')
fig, ejes = plt.subplots(1, 3, figsize=(13, 4.5), sharex=True, sharey=True)
for eje, (nombre, datos, etiquetas) in zip(ejes, grupos):
    r = datos['mass'].corr(datos['width'])
    for fruta, color in colores.items():
        g = datos.loc[etiquetas == fruta]
        eje.scatter(g.width, g.mass, label=fruta, color=color, edgecolors='none',
                    s=36 if len(datos)<100 else 7, alpha=0.9 if len(datos)<100 else 0.13)
    eje.set(title=f'{nombre} (r = {r:.2f})', xlabel='Anchura')
ejes[0].set_ylabel('Masa')
fig.legend(*ejes[0].get_legend_handles_labels(), loc='lower center', ncol=4)
plt.tight_layout(rect=(0,0.10,1,1))
plt.show()

# Comparo medias y desviaciones por clase, además de las seis correlaciones.
for nombre, datos, etiquetas in grupos:
    print(nombre, len(datos))
    print(datos.groupby(etiquetas).agg(['mean','std']).round(2).to_string())
    print(datos.corr().round(3))
    for fruta in colores:
        g = datos.loc[etiquetas == fruta]
        print(fruta, 'r masa-anchura', round(g.mass.corr(g.width), 3))

# **Observo** que la correlación global pasa de 0,85 en entrenamiento a −0,01 con el primer generador y a 0,83 con el segundo. **Sé** que una correlación global puede ocultar diferencias entre clases. **Deduzco** que conviene comprobar las relaciones internas. En manzanas pasa de 0,45 a 0,40 y en naranjas de 0,96 a 0,91 con la simulación multivariada. Se aproxima mejor la tendencia, aunque la distribución normal puede producir tamaños extremos. Las dos estrategias también difieren en el etiquetado y las proporciones, por lo que no se puede atribuir todo el efecto a la covarianza.
# %% Bloque 21 
# Cada método se compara por separado con los 47 frutos reales.
arbol_multi = DecisionTreeClassifier(random_state=RANDOM_STATE)
arbol_multi.fit(pd.concat([X_train, X_multi], ignore_index=True),
                pd.concat([y_train, y_multi], ignore_index=True))
print('Profundidad del árbol multivariado', arbol_multi.get_depth())

# ## 6. Validación cruzada de los tres entrenamientos
# Para cada estrategia, GridSearchCV compara 24 configuraciones con las mismas cuatro particiones. La función fit del estimador genera los datos dentro de cada ronda. El grupo de validación solo contiene frutas reales. Las medias de la búsqueda sirven para elegir parámetros y pueden ser optimistas.
# %% Bloque 22 
from sklearn.base import BaseEstimator, ClassifierMixin

# fit añade ejemplos solo al entrenamiento. predict recibe frutos reales.
class ArbolAumentado(ClassifierMixin, BaseEstimator):
    def __init__(self, metodo='independiente', criterion='gini', max_depth=None, min_samples_leaf=1):
        self.metodo = metodo
        self.criterion = criterion
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf

    def fit(self, X, y):
        generador = simular_por_clase if self.metodo == 'multivariado' else aumentar
        xs, ys = generador(X, y)
        self.arbol_ = DecisionTreeClassifier(random_state=RANDOM_STATE,
                                            criterion=self.criterion, max_depth=self.max_depth,
                                            min_samples_leaf=self.min_samples_leaf)
        self.arbol_.fit(pd.concat([X, xs], ignore_index=True),
                        pd.concat([y, ys], ignore_index=True))
        self.classes_ = self.arbol_.classes_
        return self

    def predict(self, X):
        return self.arbol_.predict(X)

# %% Bloque 23 
# Comparamos las dos estrategias usando exactamente las mismas particiones.
cv = StratifiedKFold(n_splits=4, shuffle=True, random_state=RANDOM_STATE)
parametros = {'criterion': ['gini', 'entropy'],
              'max_depth': [2, 3, 4, 5],
              'min_samples_leaf': [1, 2, 4]}

def optimizar(modelo):
    grid = GridSearchCV(modelo, parametros, cv=cv, scoring='accuracy', refit=True)
    grid.fit(X_train, y_train)
    print(grid.best_params_, f'Accuracy media en CV = {grid.best_score_:.2%}')
    return grid.best_estimator_

print('Solo reales')
optimo = optimizar(DecisionTreeClassifier(random_state=RANDOM_STATE))
print('Con aumento')
optimo_amp = optimizar(ArbolAumentado()).arbol_
print('Multivariado por clase')
optimo_multi = optimizar(ArbolAumentado(metodo='multivariado')).arbol_

# **Interpretación.** Las mejores medias de validación fueron 82,77 % con datos reales, 74,62 % con simulación independiente y 72,73 % con simulación multivariada. Conservar mejor una correlación no garantiza una mejor separación entre clases.
# ## 7. Evaluación sobre los 12 frutos reales
# La **accuracy** mide la proporción de aciertos. El **F1 macro** promedia el F1 de las cuatro clases dando el mismo peso a cada fruta.
# %% Bloque 24 
# Ajustamos cada candidato y medimos el rendimiento sobre los mismos frutos reales.
# Los árboles aumentados ya están ajustados. No volvemos a entrenarlos aquí.
for modelo in candidatos.values():
    modelo.fit(X_train, y_train)

modelos = {**candidatos, 'Árbol optimizado': optimo, 'Árbol aumentado': ampliado,
           'Árbol aumentado y optimizado': optimo_amp,
           'Multivariado': arbol_multi, 'Multivariado ajustado': optimo_multi}
predicciones = {}
filas = []
for nombre, modelo in modelos.items():
    pred = modelo.predict(X_test)
    predicciones[nombre] = pred
    train = modelo.score(X_train, y_train)  # Solo los 47 frutos reales
    test = accuracy_score(y_test, pred)
    filas.append([nombre, train, test, train - test, (pred == y_test).sum(),
                  f1_score(y_test, pred, average='macro')])

tabla = pd.DataFrame(filas, columns=['Modelo', 'Train', 'Test', 'Diferencia', 'Aciertos', 'F1 macro'])
print(tabla.round(3).to_string(index=False))

# Los árboles sin restricciones aciertan 11 de 12 en las tres estrategias, con profundidades 4, 19 y 28. El árbol multivariado ajustado acierta 10. En la tabla, «Árbol aumentado» identifica el método independiente con SVM. «Multivariado» identifica el segundo método. Los porcentajes de entrenamiento solo usan las 47 frutas reales.
# ### 7.1. Informe por clase
# La precisión indica qué proporción de las predicciones de una clase es correcta. El recall mide qué proporción de los frutos reales de esa clase se reconoce. El F1 combina ambas medidas y el soporte indica cuántos casos reales hay.
# %% Bloque 25 
# Comparamos el candidato elegido y los seis árboles del experimento.
seleccion = [elegido, 'Árbol', 'Árbol optimizado', 'Árbol aumentado',
             'Árbol aumentado y optimizado', 'Multivariado', 'Multivariado ajustado']
for nombre in seleccion:
    print(nombre)
    print(classification_report(y_test, predicciones[nombre], digits=2, zero_division=0))

# **Interpretación.** La mandarina tiene un soporte de uno. Acertar esa única predicción da un recall de 1,00 para la clase, pero no permite estimar con precisión el rendimiento en otras mandarinas.
# 
# ### 7.2. Matrices de confusión
# Las filas representan las clases reales y las columnas las predicciones. Buscamos los errores fuera de la diagonal.
# %% Bloque 26 
# Mostramos los errores de los doce modelos en la misma escala.
for grupo in [list(modelos)[:6], list(modelos)[6:10], list(modelos)[10:]]:
    fig, ejes = plt.subplots(len(grupo)//2, 2, figsize=(10, 4.5 * (len(grupo)//2)))
    for eje, nombre in zip(ejes.flat, grupo):
        eje.grid(False)
        ConfusionMatrixDisplay.from_predictions(
            y_test, predicciones[nombre], labels=base.classes_, ax=eje, cmap='Blues',
            colorbar=False, values_format='d', im_kw={'vmin': 0, 'vmax': 4})
        eje.set(title=nombre, xlabel='Predicción', ylabel='Fruta real')
    plt.tight_layout()
    plt.show()

# **Interpretación.** Con datos reales, el árbol ajustado confunde una naranja con una manzana. Con el primer aumento desvía una naranja a limón. Tras el aumento multivariado y el ajuste, confunde dos naranjas, una con cada clase. Su sensibilidad para naranja baja del 75 % al 50 %.
# ## 8. Visualización de los árboles optimizados
# Empezamos en la raíz y seguimos la rama izquierda si se cumple la condición. En caso contrario seguimos la derecha. Mostramos los primeros niveles de cada árbol para facilitar la lectura.
# %% Bloque 27 
# Si aparece (...), la rama continúa por debajo del nivel mostrado.
for nombre, modelo in [('Solo reales', optimo), ('Aumento independiente', optimo_amp), ('Multivariado por clase', optimo_multi)]:
    plt.figure(figsize=(14, 6))
    plot_tree(modelo, feature_names=list(X.columns), class_names=list(modelo.classes_),
              max_depth=2, filled=True, rounded=True, fontsize=9, impurity=False)
    plt.title(nombre)
    plt.tight_layout()
    plt.show()

# El primer corte sobre anchura cambia de 6,65 a 6,78 y a 6,90. Reviso las reglas completas del árbol ajustado con datos reales y los errores de los tres árboles ajustados.
# %% Bloque 28 
from sklearn.tree import export_text
print(export_text(optimo, feature_names=list(X.columns), decimals=3))
for nombre, modelo in [('Reales', optimo), ('Independientes', optimo_amp), ('Multivariados', optimo_multi)]:
    revision = X_test.assign(real=y_test, prediccion=modelo.predict(X_test))
    print(nombre, 'profundidad', modelo.get_depth())
    print(revision[revision.real != revision.prediccion])
print('Correlación sin las tres naranjas de mayor masa (solo análisis descriptivo)')
print(X.loc[X.mass <= limite, ['mass','width']].corr())

# ## 9. Discusión y ejemplo de aplicación
# KNN obtiene la mejor media inicial y comparte con SVM los 12 aciertos de prueba. Un error cambia la tasa en 8,33 puntos. Ya conocíamos esta prueba antes de proponer la segunda simulación, por lo que el contraste adicional es exploratorio. Para confirmar la comparación hacen falta lotes nuevos y más mandarinas.
# 
# Si aplicara el ejercicio a una línea de clasificación, probaría KNN y SVM en paralelo con la clasificación manual. Si el personal necesitara explicar cada decisión, elegiría el árbol ajustado con datos reales y verificaría la calibración de los sensores cerca de los umbrales. El ejercicio no mide la velocidad de una línea real.
