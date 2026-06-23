from sqlalchemy import create_engine
import pandas as pd

# Configuración de la conexión a bases de datos
conn_string_origen = 'mssql+pyodbc://sa:Prueba.12345@192.168.3.206/REPORT_POWER?driver=ODBC+Driver+17+for+SQL+Server'
engine_origen = create_engine(conn_string_origen)

# Usando Windows Authentication
server_name = 'DESKTOP-K6HIFFS'
database_name = 'dm_productividad'

# Crear la cadena de conexión para SQLAlchemy
conn_string_destino = f'mssql+pyodbc://@{server_name}/{database_name}?driver=ODBC+Driver+17+for+SQL+Server'
engine_destino = create_engine(conn_string_destino)

query = "SELECT * FROM AGENCIA"
df = pd.read_sql(query, engine_origen)

df = df[['PERIODO', 'ID_AGENCIA', 'META_TOTAL', 'META_AJUSTADA', 'CRECIMIENTO_META']]

df = df[df['PERIODO'] >= '202602'].copy()

df.rename(columns={
    'PERIODO': 'Periodo',
    'ID_AGENCIA': 'IdSAgencia',
    'META_TOTAL': 'ColocacionNumMeta',
    'META_AJUSTADA': 'ColocacionNumMetaAjus',
    'CRECIMIENTO_META': 'ColocacionMontoMeta',
    }, inplace=True)

df['ColocacionMontoMetaAjus'] = df['ColocacionMontoMeta']

df['IdSAgencia'] = df['IdSAgencia'].astype('int')

df.sort_values(['Periodo', 'IdSAgencia'], inplace=True)

df.to_sql('FctMensual', con=engine_destino, if_exists='replace', index=False)

engine_origen.dispose()
engine_destino.dispose()
