# Simulador de Cargas Eléctricas, Fuerzas y Campo Eléctrico

**Asignatura:** Mecánica y Electromagnetismo (Tercer Parcial)  
**Institución:** Instituto Politécnico Nacional – Escuela Superior de Cómputo (ESCOM)  
**Grupo:** 2CV2  
**Integrantes:**  
Moctezuma Pérez Carlo Emiliano  

## Descripción
Aplicación desarrollada en Python que modela sistemas de cargas eléctricas puntuales en 1D y 2D. A partir de la Ley de Coulomb y el principio de superposición, calcula distancias, fuerzas electrostáticas individuales y netas sobre una carga objetivo, así como el campo eléctrico total en múltiples puntos de observación definidos por el usuario, generando representaciones vectoriales gráficas.

## Lenguaje y Librerías
- **Lenguaje:** Python 3.10 o superior
- **Librerías externas:**
  - `numpy`: manejo de mallas de coordenadas y operaciones vectoriales.
  - `matplotlib`: visualización gráfica de cargas, vectores de fuerza y campo eléctrico.

## Instalación y Ejecución
1. Clonar el repositorio o descomprimir la carpeta del proyecto:
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd simulador-cargas
   
2. Instalar las dependencias necesarias:
   ```bash
   pip install numpy matplotlib

3. Ejecutar el programa principal:
   ```bash
   python simulador_cargas.py

## Ejemplo de UsoAl ejecutar el script:
Seleccione la opción 1 para ingresar datos personalizados:
- Dimensión: 2D
- Número de cargas: 3
- - q1 = +2.0 uC en (0.0, 0.0) m
  - q2 = -3.0 uC en (0.40, 0.0) m
  - q3 = +4.0 uC en (0.0, 0.30) m
- Carga objetivo: 1 (q1)
- Puntos de campo: P1(0.40, 0.30) m, P2(0.20, 0.00) m, P3(0.20, 0.15) m

El programa imprimirá en consola las componentes $(x, y)$, magnitudes y ángulos de cada fuerza y campo, y abrirá una ventana gráfica con los diagramas vectoriales correspondientes.
