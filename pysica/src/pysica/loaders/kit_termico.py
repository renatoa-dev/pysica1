from pysica.loaders.base_loader import BaseLoader
import pandas as pd
from pysica.utils import agua
import logging

class KitLoader(BaseLoader):
    def __init__(self, **kwargs) -> None:
        self.file_path = "C:\\Users\\Renato\\dev\\Dados\\kit Térmico\\KIT Térmico LIMPO.xls"
        self.sheets = range(0,6)
        self.usecols = "A:H"
        self.file_type = 'excel'
        self.sheets_power = []
        super().__init__(**kwargs)
    
    

    def read_file(self, **kwargs):
        return super().read_file(**kwargs)
    
    def read_excel(self):
        logging.debug('Leitura de excel pela subclasse')
        logging.debug(__name__)
        with pd.ExcelFile(self.file_path) as xls: 
            if not self.sheets:
                self.sheets = xls.sheet_names
            if self.sheets:
                for sh in self.sheets:
                    df = pd.read_excel(xls, sh, usecols=self.usecols) 
                    logging.debug(sh)
                    self.dict_dfs.update({(self.file_path, sh,):df})
        return self.dict_dfs

    def process_dfs(self):
        df = pd.concat(list(self.dict_dfs.values())).reset_index()

        # usa as unidades
        df['flowrate'] = df['flowrate'].astype('pint[lb/h]')
        df['enthalpy'] = df['enthalpy'].astype('pint[BTU/lb]')
        df['pressure'] = df['pressure'].astype('pint[psi]')
        df['temp'] = df['temp'].astype('pint[degF]')
        df['MWT'] = df['MWT'].astype('pint[MW]')

        # convertendo
        df['flowrate'] = df['flowrate'].astype('pint[lb/h]')
        df['enthalpy'] = df['enthalpy'].astype('pint[BTU/lb]')
        df['pressure'] = df['pressure'].astype('pint[psi]')
        df['temp'] = df['temp'].astype('pint[degF]')
        df['MWT'] = df['MWT'].astype('pint[MW]')

        def get_props(l):
            P = l.pressure.to('MPa')
            P = P.magnitude
            #print(P)
            h = l.enthalpy.magnitude
            #print(h)
            a = None
            try:
                
                a = agua(P=P, h=h)
            except Exception as e:
                pass
            return a 
        df['iapws'] = df.apply(get_props, axis=1)
        def iapws_var(l, var):
            v = None
            if l is not None:
                try:
                    v = getattr(l,var)
                except Exception as e:
                    #str(l)
                    #print(e, l, v)
                    pass
                return v
            else: 
                return None
        df['s']=df.iapws.apply(iapws_var, args=('s',))
        df['MASSF'] = df.flowrate.pint.magnitude
        df['power'] = df.MWT.pint.magnitude
        df['P'] = df.pressure.pint.magnitude
        df['T'] = df.temp.pint.magnitude
        df['h'] = df.enthalpy.pint.magnitude
        df['x_97'] = df.iapws.apply(iapws_var, args=('x',))
        df.s.astype("pint[kJ/kg/K]")

        fff = df[df.no==1][['power', 'MASSF']].values
        df['MASSF_MAIN'] = None
        for i in fff:
            df['MASSF_MAIN'] = df.apply(lambda l: i[1] if l.power==i[0] else l['MASSF_MAIN'], axis=1)
            #print(.loc[df.power==i[0]] = i[1])
            #df[df.power==i[0]].loc['MASSF_MAIN'] = i[1]
        return df

    #MONGO_DATABASE = 'Teste_1'

#ps = pysica.PySICA()


