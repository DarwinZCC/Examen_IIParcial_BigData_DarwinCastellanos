import pandas as pd

try:
    df_ventas = pd.read_csv('ventas.csv')
    df_clientes = pd.read_csv('clientes.csv')
    df_productos = pd.read_csv('productos.csv')
    
    for col in ['Cantidad', 'Precio_Unitario', 'Total']:
        df_ventas[col] = pd.to_numeric(df_ventas[col], errors='coerce').fillna(0)

    df_reporte = pd.merge(df_ventas, df_clientes[['ID_Cliente', 'Ciudad', 'Categoria_Cliente', 'Cliente']], on='ID_Cliente', how='left')
    df_reporte = pd.merge(df_reporte, df_productos[['ID_Producto', 'Producto']], on='ID_Producto', how='left')

except FileNotFoundError:
    print("Error: Asegúrate de que los archivos CSV existan.")
    exit()

columnas_agrupacion = ['Cliente', 'Producto', 'Ciudad', 'Categoria_Cliente']

metricas = {
    'Total': 'sum',
    'Precio_Unitario': 'mean',
    'ID_Venta': 'count'
}

df_agrupado = df_reporte.groupby(columnas_agrupacion).agg(metricas).reset_index()

df_agrupado = df_agrupado.rename(columns={'Total': 'Suma_Total', 
                                          'Precio_Unitario': 'Promedio_Precio_Unitario',
                                          'ID_Venta': 'Cantidad_Compras'})

df_agrupado = df_agrupado.sort_values(by=['Ciudad', 'Suma_Total'], ascending=[True, False])

df_agrupado.to_csv('reporte_multinivel.csv', index=False)
print("Reporte multinivel exportado a 'reporte_multinivel.csv'.")

df_ciudad_total = df_agrupado.groupby('Ciudad')['Suma_Total'].sum().idxmax()

df_cliente_productos = df_agrupado.groupby('Cliente')['Producto'].nunique()
cliente_mayor_variedad = df_cliente_productos.idxmax()
variedad_productos = df_cliente_productos.max()


print("\n--- INDICADORES CLAVE DEL REPORTE ---")
print(f"Ciudad con mayor volumen total de ventas: {df_ciudad_total}")
print(f"Cliente con mayor variedad de productos: {cliente_mayor_variedad} (con {variedad_productos} productos)")