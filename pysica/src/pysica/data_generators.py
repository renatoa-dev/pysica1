
# TODO: 04xxx
# geradores de dados
# 
# 04xxx - busca por banco de dados de propriedades termodinâmicas e químicas,
# fornar estar propriedades conhecidas e disponíveis se forem livres.
# TODO: criar outros geradores de dados. Experimentar com VRTherm


# remover este import
#from jupyter_pysica import *

from pysica.utils import *
import pysica.odm as odm
import iapws
import numpy as np
import logging
from pysica.constantes import *
#from utils import DatabaseManager

logging.basicConfig(level=logging.DEBUG)


ORIGENS = [
    {'name':"SICA1_SQL", 'description': "Banco de dados com médias do SICA para reconciliação "},
    {'name':"ANGRA1_DVR",'description': "Banco de dados de reconciliação Belsim/ValiPerformnce"},
    {'name':"SICA_TXT",'description': "Arquivos de texto do SICA"},
    {'name':"UPRATE",'description': "Dados do Aumento de Potência"},
    {'name':"SIMULADOR_A1",'description': "Arquivos de dados do Simulador de Angra 1"},
    {'name':"OVATION",'description': "Arquivos de dados do Ovation"},
    {'name':"SIMULADOR_OVATION",'description': "Arquivos de dados do Ovation"},
    {'name':"MAXIMO",'description': "Banco de dados Máximo (manutenção)"},
    {'name':"OSCILOSCOPIO",'description': "Leituras do oscilógrafo"},
    {'name':"CONFIG_A1",'description': "Leituras do oscilógrafo"},
    {'name':"LV",'description': "Listagem de Válvulas"},
    {'name':"LSPR",'description': "Lista de Set Points e Ranges"},
    {'name':"SISTEMAS_A1",'description': "lista de sistemas de Angra 1"},
    {'name':"FLUXOGRAMAS",'description': "Fluxogramas A1: metadados do PDF"},
    {'name':"EMSO",'description': "Arquivos de simulação do EMSO"},  
    {'name':"SINCRONIA",'description': "Sincronia documentos"}, 
    {'name':"DWSIM",'description': "Sincronia documentos"}
     
]

"""
def popular_db(db_name = MONGO_DATABASE):
    dbm = DatabaseManager()
    logging.info("Resetando base de dados {}".format(db_name))
    dbm.reset_database()
    dbm.popular_origens(ORIGENS)
"""



def iapws_df_generator():
    agua = iapws.IAPWS97
    Qdd = ur.Quantity
    T = Qdd(np.linspace(23, 373, 100), 'degC')
    P1 = Qdd(np.linspace(200, 8000, 50), 'kPa')
    P2 = Qdd(np.linspace(1, 200, 50), 'kPa')
    P3 = Qdd(np.linspace(8000, 21000, 50), 'kPa')
    P = np.concatenate([P1, P2, P3])
    x1 = np.linspace(0, 1, 20)
    x2 = np.linspace(0, 0.1, 10)
    x3 = np.linspace(0.9, 1, 10)
    x = np.concatenate([x1, x2, x3])
    H = Qdd(np.linspace(50, 5000, 100), 'kJ/kg')
    #list_T.to('kelvin').magnitude

    inputs_sat = np.array(np.meshgrid(T.to('kelvin').magnitude, x)).T.reshape(-1, 2)
    inputs_nonsat = np.array(np.meshgrid(T.to('kelvin').magnitude, P.to('MPa').magnitude)).T.reshape(-1, 2)
    inputs_Hcte = np.array(np.meshgrid(H.magnitude, P.to('MPa').magnitude)).T.reshape(-1, 2)

    sat_props = np.array([agua(T = l[0], x=l[1]) for l in inputs_sat])
    nonsat_props = np.array([agua(T = l[0], P=l[1]) for l in inputs_nonsat])
    hcte_props = np.array([agua(h = l[0], P=l[1]) for l in inputs_Hcte])
    
    dict_sat = {'h': np.array([prop.h for prop in sat_props]),
                 's': np.array([prop.s for prop in sat_props]),
                 'x': np.array([prop.x for prop in sat_props]),
                 'P': np.array([prop.P for prop in sat_props]),
                  'T': np.array([prop.T for prop in sat_props]),
                'v': np.array([prop.v for prop in sat_props]),
                'u': np.array([prop.u for prop in sat_props]),
                'g': np.array([prop.g for prop in sat_props]),
                'Z_liq': np.array([np.float64(prop.Liquid.Z) for prop in sat_props]),
                'Z_vap': np.array([np.float64(prop.Vapor.Z) for prop in sat_props]),
                'cp_liq': np.array([np.float64(prop.Liquid.cp) for prop in sat_props]),
                'cp_vap': np.array([np.float64(prop.Vapor.cp) for prop in sat_props]),
                'cv_liq': np.array([np.float64(prop.Liquid.cv) for prop in sat_props]),
                'cv_vap': np.array([np.float64(prop.Vapor.cv) for prop in sat_props]),
                 }
    df_sat = pd.DataFrame(dict_sat)
    dict_nonsat = {'h': np.array([prop.h for prop in nonsat_props]),
                 's': np.array([prop.s for prop in nonsat_props]),
                 'x': np.array([prop.x for prop in nonsat_props]),
                 'P': np.array([prop.P for prop in nonsat_props]),
                  'T': np.array([prop.T for prop in nonsat_props]),
                   'v': np.array([prop.v for prop in nonsat_props]),
                   'u': np.array([prop.u for prop in nonsat_props]),
                   'g': np.array([prop.g for prop in nonsat_props]),
                   'Z_liq': np.array([np.float64(prop.Liquid.Z) for prop in nonsat_props]),
                    'Z_vap': np.array([np.float64(prop.Vapor.Z) for prop in nonsat_props]),
                   'cp_liq': np.array([np.float64(prop.Liquid.cp) for prop in nonsat_props]),
                    'cp_vap': np.array([np.float64(prop.Vapor.cp) for prop in nonsat_props]),
                   'cv_liq': np.array([np.float64(prop.Liquid.cv) for prop in nonsat_props]),
                    'cv_vap': np.array([np.float64(prop.Vapor.cv) for prop in nonsat_props]),
                 }
    df_nonsat = pd.DataFrame(dict_nonsat)

    dict_Hcte = {'h': np.array([prop.h for prop in hcte_props]),
                 's': np.array([prop.s for prop in hcte_props]),
                 'x': np.array([prop.x for prop in hcte_props]),
                 'P': np.array([prop.P for prop in hcte_props]),
                  'T': np.array([prop.T for prop in hcte_props]),
                   'v': np.array([prop.v for prop in hcte_props]),
                   'u': np.array([prop.u for prop in hcte_props]),
                 'g': np.array([prop.g for prop in hcte_props]),
                 'Z_liq': np.array([np.float64(prop.Liquid.Z) for prop in hcte_props]),
                    'Z_vap': np.array([np.float64(prop.Vapor.Z) for prop in hcte_props]),
                 'cp_liq': np.array([np.float64(prop.Liquid.cp) for prop in hcte_props]),
                    'cp_vap': np.array([np.float64(prop.Vapor.cp) for prop in hcte_props]),
                 'cv_liq': np.array([np.float64(prop.Liquid.cv) for prop in hcte_props]),
                    'cv_vap': np.array([np.float64(prop.Vapor.cv) for prop in hcte_props]),
                 }
    df_hcte = pd.DataFrame(dict_Hcte)

    def region_teste(x):
        if x == 0:
            return 'Lsat'
        elif x == 1:
            return 'Vsat'
        else:
            return 'LV'
    df_sat['reg'] = df_sat['x'].apply(region_teste)  

    def region_teste2(x):
        if x == 0:
            return 'L'
        elif x == 1:
            return 'V'
        else:
            return 'LV'
    df_nonsat['reg'] = df_nonsat['x'].apply(region_teste2)  

    df_hcte['reg'] = df_hcte['x'].apply(lambda x: 'H cte')  

    df = pd.concat([df_sat, df_nonsat, df_hcte])

    df['h-u'] = df['h'] - df['u']
    df['T_grC'] = df['T'] - 273.15
    df['P_bar'] = df['P']*10
    df['Pv'] = df['P']*df['v']*1000

    #fig = px.line(df, x='s', y='h', color='reg')
    #fig.show()
    return df

