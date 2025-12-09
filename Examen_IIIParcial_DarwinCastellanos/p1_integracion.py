import pandas as pd
import numpy as np

try:
    df_ventas = pd.read_csv('ventas.csv')
    df_clientes = pd.read_csv('clientes.csv')
    df_productos = pd.read_csv('productos.csv')
except FileNotFoundError:
    print("Error: Asegúrate de que los archivos CSV existan.")
    exit()

filas_iniciales = len(df_ventas)

productos_validos = df_productos['ID_Producto'].unique()
df_ventas = df_ventas[df_ventas['ID_Producto'].isin(productos_validos)]

clientes_validos = df_clientes['ID_Cliente'].unique()
df_ventas = df_ventas[df_ventas['ID_Cliente'].isin(clientes_validos)]

for col in ['Cantidad', 'Precio_Unitario', 'Total']:
    df_ventas[col] = pd.to_numeric(df_ventas[col], errors='coerce')
    promedio = df_ventas[col].mean()
    df_ventas[col] = df_ventas[col].fillna(promedio)

df_final = pd.merge(df_ventas, df_clientes, on='ID_Cliente', how='left')
df_final = pd.merge(df_final, df_productos, on='ID_Producto', how='left')

filas_finales = len(df_final)
filas_rechazadas_total = filas_iniciales - filas_finales

print("--- INFORME FINAL DE INTEGRACIÓN ---")
print(f"Filas iniciales: {filas_iniciales}")
print(f"Filas rechazadas: {filas_rechazadas_total}")
print(f"Filas finales: {filas_finales}")
print("\nPrimeras 10 filas del DataFrame integrado:")
print(df_final.head(10))