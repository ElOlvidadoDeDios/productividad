from sqlalchemy import create_engine
import pandas as pd

#############################
### EXTRACT
#############################

###==========================
### Conexion a bases de datos
###==========================

### Database upstream

user_upstream = 'sa'
pwd_upstream = 'Prueba.12345'
server_upstream = '192.168.3.206'
database_upstream = 'REPORT_POWER'

conn_string_upstream = f'mssql+pyodbc://{user_upstream}:{pwd_upstream}@{server_upstream}/{database_upstream}?driver=ODBC+Driver+17+for+SQL+Server'
engine_upstream = create_engine(conn_string_upstream)

### Database downstream

server_downstream = 'DESKTOP-K6HIFFS'
database_downstream = 'dm_productividad'

conn_string_downstream = f'mssql+pyodbc://@{server_downstream}/{database_downstream}?driver=ODBC+Driver+17+for+SQL+Server'
engine_downstream = create_engine(conn_string_downstream)

###==========================
### T-SQL Queries
###==========================

###------------------------
### Tabla "Fct_Diario_Real"
###------------------------

# Campos: Fecha, Asesor, IdAsesor, IdSAgencia, Cartera, Mora9, Mora31

query = """
SELECT
	META.FECHA,
	META.ID_AGENCIA,
	META.META_DIARIA,
	PROY.PROYECCION_DIARIA,
	META.CRECIMIENTO_META_DIARIA,
	PROY.CRECIMIENTO_PROYECCION_DIARIA
FROM META_AGENCIA_DIARIA META
	RIGHT JOIN PROYECCION_AGENCIA_DIARIA PROY
		ON PROY.ID_AGENCIA = META.ID_AGENCIA
		   AND PROY.FECHA = META.FECHA
WHERE META.FECHA >= '20260201'
;
"""
df = pd.read_sql(query, engine_upstream)

#############################
### TRANSFORM
#############################

df.rename(columns={
    'FECHA': 'Fecha',
    'ID_AGENCIA': 'IdSAgencia',
    'META_DIARIA': 'ColocacionNumMeta',
    'PROYECCION_DIARIA': 'ColocacionNumProy',
    'CRECIMIENTO_META_DIARIA': 'ColocacionMontoMeta',
	'CRECIMIENTO_PROYECCION_DIARIA': 'ColocacionMontoProy'
    }, inplace=True)

df['IdSAgencia'] = df['IdSAgencia'].astype('int')

df['ColocacionMontoMeta'] = df['ColocacionMontoMeta'].fillna(0)
df['ColocacionMontoProy'] = df['ColocacionMontoProy'].fillna(0)

df.sort_values(['Fecha', 'IdSAgencia'], inplace=True)

#############################
### LOAD
#############################

df.to_sql('FctDiario_MetaProy', con=engine_downstream, if_exists='replace', index=False)

###=============================
### Desconexion a bases de datos
###=============================

engine_upstream.dispose()
engine_downstream.dispose()
