import pandas as pd
import numpy as np

try:
    df = pd.read_csv('ventas.csv')
    df_productos = pd.read_csv('productos.csv')
    df = pd.merge(df, df_productos[['ID_Producto', 'Producto']], on='ID_Producto', how='left')
    
    for col in ['Cantidad', 'Precio_Unitario', 'Total']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

except FileNotFoundError:
    print("Error: Asegúrate de que los archivos CSV existan.")
    exit()

df['Subtotal_Calculado'] = df['Cantidad'] * df['Precio_Unitario']
df['Diferencia_Absoluta'] = np.abs(df['Total'] - df['Subtotal_Calculado'])

df['Base_Comparacion'] = np.where(df['Subtotal_Calculado'] == 0, df['Total'], df['Subtotal_Calculado'])
df['Base_Comparacion'] = np.where(df['Base_Comparacion'] == 0, 1, df['Base_Comparacion'])

df['Error_Relativo'] = (df['Diferencia_Absoluta'] / df['Base_Comparacion']) * 100

umbral_error = 5.0
df['Es_Inconsistente'] = df['Error_Relativo'] > umbral_error
df_inconsistente = df[df['Es_Inconsistente']].copy()

columnas_exportar = [
    'ID_Venta', 'ID_Producto', 'Producto', 'Cantidad', 'Precio_Unitario', 
    'Subtotal_Calculado', 'Total', 'Diferencia_Absoluta', 'Error_Relativo'
]
df_inconsistente.to_csv('inconsistencias.csv', index=False, columns=columnas_exportar)

total_inconsistentes = len(df_inconsistente)
promedio_error_relativo = df_inconsistente['Error_Relativo'].mean() if total_inconsistentes > 0 else 0

if total_inconsistentes > 0:
    producto_mas_inconsistente = df_inconsistente['Producto'].mode().iloc[0]
else:
    producto_mas_inconsistente = "N/A"

print("\n--- MÉTRICAS DE INCONSISTENCIAS ---")
print(f"Total de registros inconsistentes: {total_inconsistentes}")
print(f"Promedio del Error Relativo: {promedio_error_relativo:.2f}%")
print(f"Producto con más inconsistencias: {producto_mas_inconsistente}")