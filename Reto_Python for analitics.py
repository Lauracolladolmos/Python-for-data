# RETO-TEST PYTHON FOR DATA: ENUNCIADOS
import psycopg2
import pandas as pd
pd.set_option('display.max_columns', None)
# pd.set_option('display.max_rows', None)
import plotly.express as px

conn = psycopg2.connect(
    host="localhost",
    database="northwind",
    user="postgres",
    password="admin"
)

#EJERCICIO 2

#¿Cuántos empleados tenemos contratados en 'Global Importaciones'? Indica su id, nombre, apellido, ciudad y país

query = """
SELECT employee_id, first_name, last_name, city, country
FROM employees;
"""
empleados = pd.read_sql_query(query, conn)
print(empleados)

# ¿Qué productos tenemos? Indica el id del producto, id del proveedor, nombre del producto, precio por unidad, unidades en stock, unidades pedidas al proveedor y productos descontinuados.

sql_query = '''
SELECT product_id,
       supplier_id, 
       product_name AS "Nombre_Producto", 
       unit_price AS "Precio_Unidad", 
       units_in_stock AS "Unidades_Stock", 
       units_on_order AS "Unidades_Pedidas", 
       discontinued AS "Producto_Descontinuado"
FROM products;
'''
cursor = conn.cursor()
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
productos = pd.DataFrame(rows, columns=colnames)
print(productos.head())

#¿Tenemos productos descontinuados?. Indica el nombre del producto, y cantidad que nos queda en stock. El atributo Discontinued es un booleano: si es igual a 1 el producto ha sido descontinuado.)

sql_query = '''
SELECT product_name AS "Nombre_Producto",
       units_in_stock AS "Stock"
FROM products
WHERE discontinued = 1;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
descontinuados = pd.DataFrame(rows, columns=colnames)
print(descontinuados.head())

#¿Qué proveedores tenemos? Indica el id de la compañía, nombre de la  compañía, ciudad y país

sql_query = '''
SELECT supplier_id AS "ID_Proveedor",
       company_name AS "Nombre_Compania",
       city AS "Ciudad",
       country AS "Pais"
FROM suppliers;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
proveedores = pd.DataFrame(rows, columns=colnames)
print(proveedores.head())

# ¿Qué pedidos hemos tenido? Indica el número de pedido, id del cliente,id del transportista, dia del pedido, día requerido de llegada y día de llegada real.

sql_query = '''
SELECT order_id AS "ID_Pedido",
       customer_id AS "ID_Cliente",
       ship_via AS "ID_Transportista",
       order_date AS "Fecha_Pedido",
       required_date AS "Fecha_Requerida",
       shipped_date AS "Fecha_Envio"
FROM orders;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
pedidos = pd.DataFrame(rows, columns=colnames)
print(pedidos.head())

#¿Cuántos pedidos hemos tenido?

sql_query = 'SELECT COUNT(*) AS "Num_Pedidos" FROM orders;'
cursor.execute(sql_query)
rows = cursor.fetchall()
num_pedidos = pd.DataFrame(rows, columns=[desc[0] for desc in cursor.description])
print(num_pedidos)

# ¿Cuántos clientes tenemos? Indica el id del cliente, nombre de la compañía, ciudad y país.

sql_query = '''
SELECT customer_id AS "ID_Cliente",
       company_name AS "Nombre_Compania",
       city AS "Ciudad",
       country AS "Pais"
FROM customers;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
clientes = pd.DataFrame(rows, columns=colnames)
print(clientes.head())

# ¿Con qué empresas de transporte trabajamos? Indica su id del transportista y el nombre de la compañía.

sql_query = '''
SELECT shipper_id AS "ID_Transportista",
       company_name AS "Nombre_Compania"
FROM shippers;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
transportistas = pd.DataFrame(rows, columns=colnames)
print(transportistas.head())

# ¿Cómo son las relaciones de reporte de resultados entre los empleados?

sql_query = '''
SELECT employee_id AS "ID_Empleado",
       first_name AS "Nombre",
       last_name AS "Apellido",
       reports_to AS "Reporta_A"
FROM employees;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
reportes = pd.DataFrame(rows, columns=colnames)
print(reportes.head())

#EJERCICIO 3

# Haz un estudio de la evolución de los pedidos realizados a lo largo del tiempo. Para ello primero realiza la query necesaria para obtener los meses, años y pedidos durante cada mes. A continuación crea una línea temporal para ver dicha evolución

import matplotlib.pyplot as plt
import seaborn as sns

sql_query = '''
SELECT DATE_PART('year', order_date) AS "Año",
       DATE_PART('month', order_date) AS "Mes",
       COUNT(order_id) AS "Num_Pedidos"
FROM orders
GROUP BY "Año", "Mes"
ORDER BY "Año", "Mes";
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
evolucion = pd.DataFrame(rows, columns=colnames)
plt.figure(figsize=(12,6))
sns.lineplot(data=evolucion, x="Mes", y="Num_Pedidos", hue="Año", marker="o")
plt.title("Evolución de pedidos por mes y año")
plt.show()

# Investiga cuáles son los países donde tenemos más ventas País origen de la compañía). No es necesario realizar una query para obtener el DataFrame. A raíz de estos datos genera una columna con el continente a partir del siguiente diccionario:

sql_query = '''
SELECT c.country AS country, COUNT(o.order_id) AS num_pedidos
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.country
ORDER BY COUNT(o.order_id) DESC;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
ventas_paises = pd.DataFrame(rows, columns=colnames)

continentes = {
    'Europe' : ['Austria','Belgium','Denmark','Finland','France','Germany','Ireland','Italy','Norway','Poland','Portugal','Spain','Sweden','Switzerland','UK'],
    'America' : ['Argentina','Brazil','Canada','Mexico','USA','Venezuela']
}

def asignar_continente(pais):
    for cont, lista in continentes.items():
        if pais in lista:
            return cont
    return "Otros"

ventas_paises["continente"] = ventas_paises["country"].apply(asignar_continente)

plt.figure(figsize=(8,5))
sns.barplot(data=ventas_paises.groupby("continente")["num_pedidos"].sum().reset_index(),
            x="continente", y="num_pedidos")
plt.title("Distribución de pedidos por continente")
plt.show()


# Sabemos que algunos pedidos han llegado con retraso, además hay pedidos que no ha sido registrada su llegada. Investiga si la compañía de transporte está relacionada con ello o no. Realiza un boxplot para ver la diferencia de rango intercuartílico

sql_query = '''
SELECT ship_via AS "Transportista",
       (shipped_date - required_date) AS "Retraso"
FROM orders
WHERE shipped_date IS NOT NULL;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
retrasos = pd.DataFrame(rows, columns=colnames)
plt.figure(figsize=(10,6))
sns.boxplot(data=retrasos, x="Transportista", y="Retraso")
plt.title("Retrasos en pedidos por transportista")
plt.show()

# Hay bastante diferencia entre el precio pagado en cada pedido. Averigüa la distribución media del precio del pedido por país de procedencia del cliente. Realiza la visualización que creas más conveniente para sacar conclusiones

sql_query = '''
SELECT c.country AS country,
       AVG(od.unit_price * od.quantity) AS precio_medio
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN order_details od ON o.order_id = od.order_id
GROUP BY c.country
ORDER BY AVG(od.unit_price * od.quantity) DESC;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
precio_pais = pd.DataFrame(rows, columns=colnames)

plt.figure(figsize=(12,6))
sns.barplot(data=precio_pais, x="country", y="precio_medio")
plt.xticks(rotation=90)
plt.title("Precio medio de pedidos por país")
plt.show()

#  Investiga si existen clientes que no hayan pedido nunca. ¿Qué porcentaje de clientes no tienen pedidos registrados?

sql_query = 'SELECT COUNT(*) FROM customers;'
cursor.execute(sql_query)
total_clientes = cursor.fetchone()[0]

sql_query = 'SELECT COUNT(DISTINCT customer_id) FROM orders;'
cursor.execute(sql_query)
clientes_con_pedidos = cursor.fetchone()[0]

clientes_sin_pedidos = total_clientes - clientes_con_pedidos
porcentaje = (clientes_sin_pedidos / total_clientes) * 100

print(f"Clientes sin pedidos: {clientes_sin_pedidos} ({porcentaje:.2f}%)")

# Estudia los productos más demandados e investiga cuáles corre prisa hacer reestock Los que quedan 20 o menos y no hay unidades pedidas). Realiza la visualización que creas más conveniente para sacar conclusiones

sql_query = '''
SELECT p.product_name AS producto,
       SUM(od.quantity) AS total_demandado,
       p.units_in_stock AS stock,
       p.units_on_order AS unidades_pedidas
FROM order_details od
JOIN products p ON od.product_id = p.product_id
GROUP BY p.product_name, p.units_in_stock, p.units_on_order
ORDER BY SUM(od.quantity) DESC;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
productos_demandados = pd.DataFrame(rows, columns=colnames)

criticos = productos_demandados[(productos_demandados["stock"] <= 20) & (productos_demandados["unidades_pedidas"] == 0)]

plt.figure(figsize=(12,6))
sns.barplot(data=criticos.sort_values("stock"), x="producto", y="stock")
plt.xticks(rotation=90)
plt.title("Productos críticos para re-stock")
plt.show()

# Ejercicio 4

#Quiere saber cuándo fue la última vez que se pidió un producto de cada categoría.

sql_query = '''
SELECT c.category_id,
       c.category_name,
       MAX(o.order_date) AS ultima_fecha_pedido
FROM categories c
JOIN products p ON c.category_id = p.category_id
JOIN order_details od ON p.product_id = od.product_id
JOIN orders o ON od.order_id = o.order_id
GROUP BY c.category_id, c.category_name
ORDER BY c.category_id;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
ultima_vez_categoria = pd.DataFrame(rows, columns=colnames)
print(ultima_vez_categoria.head())

# Necesita saber si existe algún producto que nunca se haya vendido por su precio original

sql_query = '''
SELECT p.product_id, p.product_name
FROM products p
LEFT JOIN order_details od ON p.product_id = od.product_id
WHERE od.unit_price IS NULL OR od.unit_price <> p.unit_price;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
productos_no_vendidos = pd.DataFrame(rows, columns=colnames)
print(productos_no_vendidos.head())

# Quiere tener toda la información necesaria para poder identificar un tipo de producto. En concreto, tienen especial interés por los productos con categoría "Confections". Devuelve el ID del producto, el nombre del producto y su ID de categoría

sql_query = '''
SELECT p.product_id, p.product_name, p.category_id
FROM products p
JOIN categories c ON p.category_id = c.category_id
WHERE c.category_name = 'Confections';
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
confections = pd.DataFrame(rows, columns=colnames)
print(confections.head())

#  Quiere saber si existe algún proveedor del que pueda prescindir ya que todos los productos que tiene se encuentran descontinuados.

sql_query = '''
SELECT s.supplier_id, s.company_name
FROM suppliers s
WHERE NOT EXISTS (
    SELECT 1
    FROM products p
    WHERE p.supplier_id = s.supplier_id
      AND p.discontinued = 0
);
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
proveedores_desc = pd.DataFrame(rows, columns=colnames)
print(proveedores_desc.head())

#  Extraer los clientes que compraron mas de 30 articulos "Chai" en un único pedido

sql_query = '''
SELECT o.customer_id, o.order_id, SUM(od.quantity) AS total_chai
FROM orders o
JOIN order_details od ON o.order_id = od.order_id
JOIN products p ON od.product_id = p.product_id
WHERE p.product_name = 'Chai'
GROUP BY o.customer_id, o.order_id
HAVING SUM(od.quantity) > 30;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
clientes_chai = pd.DataFrame(rows, columns=colnames)
print(clientes_chai.head())

# Indica los clientes cuya suma total de carga en los pedidos sea mayor de 1000

sql_query = '''
SELECT o.customer_id, SUM(o.freight) AS total_carga
FROM orders o
GROUP BY o.customer_id
HAVING SUM(o.freight) > 1000;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
clientes_carga = pd.DataFrame(rows, columns=colnames)
print(clientes_carga.head())

# Desde recursos humanos nos piden seleccionar los nombres de las ciudades con 5 o más empleadas de cara a estudiar la apertura de nuevas oficinas

sql_query = '''
SELECT city, COUNT(*) AS num_empleados
FROM employees
GROUP BY city
HAVING COUNT(*) >= 5;
'''
cursor.execute(sql_query)
rows = cursor.fetchall()
colnames = [desc[0] for desc in cursor.description]
ciudades_empleados = pd.DataFrame(rows, columns=colnames)
print(ciudades_empleados.head())
