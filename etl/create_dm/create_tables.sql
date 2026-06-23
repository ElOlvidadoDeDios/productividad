USE dm_productividad_PRUEBA

--- ==============
--- CREATE TABLES
--- ==============

--- ------------------
--- "FctMensual" Table
--- ------------------
CREATE TABLE dbo.FctMensual
(
	Periodo						VARCHAR(6)	NOT NULL,
	IdSAgencia					INT			NOT NULL,
	ColocacionNumMeta			INT			NOT NULL,
	ColocacionNumMetaAjustado	INT			NOT NULL,
	ColocacionMontoMeta			FLOAT		NOT NULL,
	ColocacionMontoMetaAjustado FLOAT		NOT NULL,
	NumeroAsesores 				INT			NOT NULL,
	NumeroAsesoresAjustado 		INT			NOT NULL
)
;


CREATE TABLE dbo.FctDiario_MetaProy
(
	Fecha						DATE		NOT NULL,
	IdSAgencia					INT			NOT NULL,
	ColocacionNumMeta			INT			NOT NULL,
	ColocacionNumProy			INT			NOT NULL,
	ColocacionMontoMeta			FLOAT		NOT NULL,
	ColocacionMontoProy			FLOAT		NOT NULL,
)
;


CREATE TABLE dbo.FctDiario_Real
(
	Fecha						DATE		NOT NULL,
	Periodo						VARCHAR		NOT NULL,
	IdSAgencia					INT			NOT NULL,
	ColocacionNumReal			INT			NOT NULL,
	ColocacionMontoReal			FLOAT		NOT NULL
)
;