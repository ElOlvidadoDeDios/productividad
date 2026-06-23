from sqlalchemy import create_engine
import pandas as pd

#############################
### EXTRACT
#############################

###==========================
### Conexion a bases de datos
###==========================

### Database upstream

user_origen = 'UsuarioDTI'
pwd_origen = 'DTI.12345'
server_origen = '192.168.10.150'
database_origen = 'TRANSACMIF'

conn_string_origen = f'mssql+pyodbc://{user_origen}:{pwd_origen}@{server_origen}/{database_origen}?driver=ODBC+Driver+17+for+SQL+Server'
engine_origen = create_engine(conn_string_origen)

### Database downstream

server_destino = 'DESKTOP-K6HIFFS'
database_destino = 'dm_productividad'

conn_string_destino = f'mssql+pyodbc://@{server_destino}/{database_destino}?driver=ODBC+Driver+17+for+SQL+Server'
engine_destino = create_engine(conn_string_destino)

###==========================
### T-SQL Queries
###==========================

###------------------------
### Tabla "Fct_Diario_Real"
###------------------------

query = """
--- =============
--- NOTAS
--- =============

/*
- Sobre agencias
	- Sobre recuperadores
- Sobre creditos extornados (improcedentes)
- Sobre creditos castigados
*/

--- =============
--- PREAMBULO
--- =============

--- -------------
--- CTEs
WITH
--- -------------

--- CTE. Productividad
CTE_Productividad AS (
	SELECT
		T2.PAGARE,
		T2.OTORGA,
		T2.MONTO_PRESTAMO,
--- ID Agencia

	CASE

	--- Distinguir agencia digital en agencia juliaca y agencia lima
		WHEN T3.ID_AGE = '98' THEN
			CASE
				WHEN RIGHT(RTRIM(T3.ID_USER), 1) = '6' THEN '06'
				WHEN RIGHT(RTRIM(T3.ID_USER), 1) = '7' THEN '07'
			END

	--- Distinguir agencia wanchaq en agencia wanchaq y agencia magisterio
		WHEN T3.ID_AGE = '01' THEN
			CASE
				WHEN RIGHT(RTRIM(T3.ID_USER), 1) <> '9' THEN '01'
				WHEN RIGHT(RTRIM(T3.ID_USER), 1) = '9' THEN '09'
			END

	--- Mantener mismo IdSAgencia para el resto de agencias
		ELSE T3.ID_AGE

	END AS IdSAgencia
/*
		CASE
			WHEN T1.AGE_ANA = '98' THEN
				CASE
					WHEN RIGHT(RTRIM(T3.ID_USER), 1) = '6' THEN '06'
					WHEN RIGHT(RTRIM(T3.ID_USER), 1) = '7' THEN '07'
					ELSE '¿Agencia?'
				END
			ELSE T1.AGE_ANA
		END AS IdSAgencia
*/
	FROM PREEC T1
		INNER JOIN PRESTAMO T2
			ON T2.PAGARE = T1.PAGARE AND T2.OTORGA = T1.OTORGA
		INNER JOIN SEGURIDAD.dbo.ANAREC T3
			ON	T3.ID_ANAREC = T1.ID_ANA
				AND T3.FLAG_ANAREC = 'A'
	WHERE
		T2.TIPO_PROD != '52'
		AND T1.PERIODO =
			(
			SELECT MIN(A.PERIODO) FROM PREEC A WHERE A.PAGARE = T1.PAGARE AND A.OTORGA = T1.OTORGA
			)
		AND T2.OTORGA >= '20260201'
)
--- ==============
--- MAIN
--- ==============

SELECT
	CAST(T.OTORGA AS DATE) AS Fecha,
	FORMAT(T.OTORGA, 'yyyyMM') AS Periodo,
	T.IdSAgencia,
	COUNT(T.PAGARE) AS [ColocacionNumReal],
	SUM(T.MONTO_PRESTAMO) AS [ColocacionMontoReal]
FROM CTE_Productividad T
GROUP BY
	T.OTORGA,
	T.IdSAgencia
ORDER BY
	T.OTORGA,
	T.IdSAgencia
;
"""

df_ColocacionReal = pd.read_sql(query, engine_origen)

#############################
### TRANSFORM
#############################

df_ColocacionReal['IdSAgencia'] = df_ColocacionReal['IdSAgencia'].astype('int')

###----------------------------
### Rellenar registros ausentes
###----------------------------

# 1. Extrae el listado único de fechas (con su Periodo) y de agencias
fechas = df_ColocacionReal[['Fecha','Periodo']].drop_duplicates()
agencias = pd.DataFrame({'IdSAgencia': df_ColocacionReal['IdSAgencia'].unique()}).sort_values('IdSAgencia')

# 2. Haz el producto cartesiano Fecha×Agencia
fechas['key'] = 1
agencias['key'] = 1
full = fechas.merge(agencias, on='key').drop(columns='key')

# 3. Mézclalo con tus datos originales
df_full = full.merge(
    df_ColocacionReal, 
    on=['Fecha','Periodo','IdSAgencia'], 
    how='left'
)

# 4. Rellena los NaN en las columnas numéricas con 0
df_full['ColocacionNumReal']   = df_full['ColocacionNumReal'].fillna(0).astype(int)
df_full['ColocacionMontoReal'] = df_full['ColocacionMontoReal'].fillna(0)

###----------------------------
### Ordenar registros
###----------------------------

df_full = df_full.sort_values(['Fecha','IdSAgencia'])

#############################
### LOAD
#############################

df_full.to_sql('FctDiario_Real', con=engine_destino, if_exists='replace', index=False)

###=============================
### Desconexion a bases de datos
###=============================

engine_origen.dispose()
engine_destino.dispose()
