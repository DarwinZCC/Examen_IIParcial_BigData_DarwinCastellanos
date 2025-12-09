import pandas as pd
import os
import re

try:
    df_ventas = pd.read_csv('ventas.csv')
    df_productos = pd.read_csv('productos.csv')
    
    df = pd.merge(df_ventas, df_productos[['ID_Producto', 'Producto']], on='ID_Producto', how='left')

    for col in ['Cantidad', 'Precio_Unitario', 'Total']:
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

except FileNotFoundError:
    print("Error: Asegúrate de que los archivos CSV existan.")
    exit()

BASE_DIR = 'salidas'
os.makedirs(BASE_DIR, exist_ok=True)

def limpiar_nombre(nombre):
    nombre_limpio = nombre.strip().replace(' ', '_')
    nombre_limpio = re.sub(r'[^\w\s-]', '', nombre_limpio).strip().lower()
    return nombre_limpio

resumen_global_list = []
productos_unicos = df['Producto'].dropna().unique()

for producto in productos_unicos:
    
    nombre_limpio_producto = limpiar_nombre(producto)
    subfolder_path = os.path.join(BASE_DIR, f"Producto={nombre_limpio_producto}")
    os.makedirs(subfolder_path, exist_ok=True)
    
    df_producto = df[df['Producto'] == producto].copy()
    
    archivo_csv = os.path.join(subfolder_path, "ventas_segmentadas.csv")
    df_producto.to_csv(archivo_csv, index=False)
    
    total_ventas = df_producto['Total'].sum()
    cantidad_registros = len(df_producto)
    precio_unitario_promedio = df_producto['Precio_Unitario'].mean()
    
    resumen_text = f"""--- Resumen de Ventas para el Producto: {producto} ---
Total de ventas del producto: {total_ventas:,.2f}
Cantidad de registros: {cantidad_registros}
Precio Unitario promedio: {precio_unitario_promedio:,.2f}
"""
    resumen_path = os.path.join(subfolder_path, "resumen.txt")
    with open(resumen_path, 'w', encoding='utf-8') as f:
        f.write(resumen_text)
        
    resumen_global_list.append({
        'Producto': producto,
        'Total_Ventas': total_ventas,
        'Cantidad_Registros': cantidad_registros,
        'Precio_Unitario_Promedio': precio_unitario_promedio
    })

df_resumen_global = pd.DataFrame(resumen_global_list)
df_resumen_global.to_csv(os.path.join(BASE_DIR, 'resumen_global.csv'), index=False)

print("\n--- INFORME FINAL DE EXPORTACIÓN ---")
print(f"Exportación segmentada completada en la carpeta: {BASE_DIR}/")
print(f"Resumen global exportado a: {BASE_DIR}/resumen_global.csv")