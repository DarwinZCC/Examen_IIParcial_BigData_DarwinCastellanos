import pandas as pd
import numpy as np

total_final_global = 0.0
ventas_por_producto = {}
chunk_mayor_contribucion = {'chunk_id': -1, 'total_ventas': 0.0}
chunk_size = 1000
chunk_id = 0

try:
    for df_chunk in pd.read_csv('ventas.csv', chunksize=chunk_size):
        chunk_id += 1
        
        for col in ['Cantidad', 'Precio_Unitario', 'Total']:
            df_chunk[col] = pd.to_numeric(df_chunk[col], errors='coerce').fillna(0)

        df_chunk['Subtotal'] = df_chunk['Cantidad'] * df_chunk['Precio_Unitario']

        condiciones = [
            df_chunk['Total'] < 5000,
            (df_chunk['Total'] >= 5000) & (df_chunk['Total'] <= 20000),
            df_chunk['Total'] > 20000
        ]
        impuestos = [0.10, 0.15, 0.18]

        df_chunk['Tasa_Impuesto'] = np.select(condiciones, impuestos, default=0.0)
        df_chunk['Impuesto'] = df_chunk['Total'] * df_chunk['Tasa_Impuesto']
        df_chunk['Total_Final'] = df_chunk['Total'] + df_chunk['Impuesto']

        total_chunk = df_chunk['Total_Final'].sum()
        total_final_global += total_chunk

        ventas_chunk_producto = df_chunk.groupby('ID_Producto')['Total_Final'].sum()
        for prod_id, total_venta in ventas_chunk_producto.items():
            ventas_por_producto[prod_id] = ventas_por_producto.get(prod_id, 0) + total_venta
            
        if total_chunk > chunk_mayor_contribucion['total_ventas']:
            chunk_mayor_contribucion['chunk_id'] = chunk_id
            chunk_mayor_contribucion['total_ventas'] = total_chunk

except FileNotFoundError:
    print("Error: Asegúrate de que 'ventas.csv' exista.")
    exit()

print("\n--- RESULTADOS DEL PROCESAMIENTO DISTRIBUIDO ---")
print(f"Total Final Global acumulado: {total_final_global:,.2f}")

if ventas_por_producto:
    series_ventas = pd.Series(ventas_por_producto)
    top_5_productos = series_ventas.nlargest(5)
    
    print("\nTop 5 productos más vendidos:")
    for id_prod, total in top_5_productos.items():
        print(f"  ID Producto {id_prod}: {total:,.2f}")
else:
    print("No hay datos de ventas por producto.")

print("\nChunk con mayor contribución en ventas:")
print(f"  Chunk ID: {chunk_mayor_contribucion['chunk_id']}")
print(f"  Total de ventas: {chunk_mayor_contribucion['total_ventas']:,.2f}")