# Database 
MONGO_DATABASE = "BancoPySICA_4"

# gui
MAIN_TITLE = "PySICA v0.0.1"

RESAMPLE_TIME=3600


# main paths
DATA_DIR = 'C:\\Users\\Renato\\dev\\Dados\\'
PYSICA_DIR = 'C:\\Users\\Renato\\dev\\pysica\\src\\pysica\\'

# PATHS
SICA_DIR = DATA_DIR+'SICA\\'
SICA_TAGFILE = SICA_DIR+'defs\\Analogicas.txt'
SICA_IMPORT_DIR = SICA_DIR+'\\import\\'
SICA_POST_IMPORT_DIR = SICA_DIR+'\\imported\\'


OVATION_DIR = DATA_DIR+'Ovation\\'
SIMULADOR_DIR = DATA_DIR+'Simulador\\'
SIMULADOR_OVATION_DIR = DATA_DIR+'Simulador Ovation\\'
OSCILOSCOPIO_DIR = DATA_DIR+'Oscilógrafo\\'

SYSTEMS_FILE = DATA_DIR+'Sistemas\\LISTA DE SISTEMAS DE ANGRA 1.xls'

CONFIG_FILE = DATA_DIR+'ConfigA1\\Excel\\Config A1 mod.xlsx'
CONFIG_MAPA = DATA_DIR+'ConfigA1\\MapaConfig.xlsx'

KIT_FILE = DATA_DIR+"kit Térmico\\KIT Térmico LIMPO.xls"

SINCRONIA_DIR = DATA_DIR+"Sincronia\\"
SINCRONIA_MAPA = DATA_DIR+"Sincronia\\Mapa.xlsx"

PINT_FILE = PYSICA_DIR+"add_units.txt"

# Data_filler
TAGVAR_DVR = {
    'name': ['Measurement', 'Mea_Acc', 'Validated','Val_Acc', 'Penalty', 'Status', 'Mea_Fil', 'Acc_Fil', 'Gain', 'Used_Pen', 'VDI_Pen', 'InUse', 'Filtered', 'Compensated', 'Eliminated'], 
    'mea_unit':['var', '', 'var', '','','Int', 'var','','','','','Int','Int','Int','Int']
    }
     
     

TAGVAR_SICA1_SQL = {'name':['Value_Average'], 'mea_unit':['var']}
    

TAGVAR_SICA_TXT = {'name':['Valor', 'Status'], 'mea_unit':['var', 'Int']}


UNITS_TO_PINT = {'GRC':'degC', 'KW':'kW', 'MW':'MW', 'KGCM2G':'technical_athmosphere', 'MMHGA':'mmHg', 'ADM':'', 'adm':'', 'KAMP':'kA', 'LPM':'liters per minute', 'AMP':'A', 'KV':'kV', 'MVAR':'MA*V', 'MICROM':'micro*m', 'TMPH':'ton/h', 'KG/L':'kg/l', 'GRC/h':'degC/h', 'FT3H':'ft*3/h','GRF':'degF', 'PC/h':'1/h', 'CMHG':'mmHg/10', 'PSI':'psi','HORA':'h', 'DIA':'day', 'MINUTO':'min'  }