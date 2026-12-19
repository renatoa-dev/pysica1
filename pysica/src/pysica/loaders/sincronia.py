#from pysica import *
import logging
import mongoengine as me
import openpyxl
from pysica.constantes import *
from pysica.utils import *
import os

logging.basicConfig(level=logging.DEBUG)




class Loader(object):
    def __init__(self, **kwargs):
        me.disconnect()
        me.connect(db=MONGO_DATABASE)
        self.origin_name = 'SINCRONIA'
        self.data_origin = odm.DataOrigin.objects(name=self.origin_name).first()
        self.origin_sistema = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
        self.dir_path = SINCRONIA_DIR
        self.mapa = SINCRONIA_MAPA
        self.sheets = ["Plan1", "Documentos Vinculados"]
        self.dfs_sh = {}
        self.dfs = {}
        self.files = []
        self.test = True
        

    def read_file(self, file_path, file=None):
        self.dfs_sh = {}
        if file=='Mapa.xlsx': return 0
        for sh in self.sheets:
            logging.info("Lendo "+file_path+" -> "+sh)
            with pd.ExcelFile(file_path) as xls:
                df_sh = None
                try: 
                    nrows = None if not self.test else 3
                    df_sh = pd.read_excel(xls, sh, nrows=nrows)
                    #if self.test:
                     #   df_sh = df_sh.head(3)
                except Exception as e:
                    logging.warning(sh, e)
                    continue
                self.dfs_sh.update({sh:df_sh})
                logging.info(sh)
                if not self.test:
                    self.file_mapper(self.dfs_sh[sh])
        if not self.test:
            self.save_file(self.dfs)    
        self.dfs.update({str(file_path):self.dfs_sh})

    def read_mapa(self, file_path = SINCRONIA_MAPA):
        logging.info("lendo mapa do SINCRONIA")
        if file_path:
            self.mapa = file_path
        else:
            self.mapa = SINCRONIA_MAPA
        
        with pd.ExcelFile(file_path) as xls:
            for sh in self.sheets: 
                self.dfs_sh.update({sh:pd.read_excel(xls, sh) })
                logging.info(sh)
                #df = self.dfs[sh]

                

    def read_batch(self, dir_path=None):
        logging.info("SINCRONIA = "+str(dir_path))
        if not dir_path: dir_path=SINCRONIA_DIR
        for root, dirs, files in os.walk(dir_path):
            logging.info(dirs)
            
            for file in files:
                if file.endswith(".xls") or file.endswith(".xlsx"):

                    full_path = os.path.join(root, file)
                    logging.info(dir)
                    logging.info(full_path)
                    self.read_file(full_path, file)
                    
    def create_mapa(self, output_file = "output.xlsx"):
        dict_cols = {}
        tuplas = []
        for file in self.dfs:
            dict_df  = self.dfs[file]
            dict_temp = {}
            #di = None
            for k in dict_df:
                tupla = (file, k,)
                tuplas.append(tupla)
                values = list(dict_df[k].columns)
                dict_cols.update({tupla: values})
                #dict_temp.update({k:list(dict_df.columns)})
            
                logging.info(file, k, values)
                #di = di.join(dit.values, columns=pd.MultiIndex.from_product([[file], [k],[di.columns]]), index=di.index)
            #dict_cols.update({file:dict_temp})
        dfff = pd.DataFrame({k: pd.Series(v) for k, v in dict_cols.items()})
        with pd.ExcelWriter(output_file) as xls:
            dfff.to_excel(xls, 'Colunas')
            #df2 = dfff.reset_index()
            #df2.to_excel(xls, 'sem index')
            #df3 = pd.melt(df2, col_level=0)
            #df3.to_excel(xls, 'sem index 2')
            #df4 = pd.melt(df3)
            #df4.to_excel(xls, 'sem index 3')
            #dfff.droplevel(0)
            #df5 = dfff.droplevel(0)
            df5 = pd.melt(dfff)
            df5.to_excel(xls, 'sem index 4')
            df5 = pd.Series(df5['value'].unique())
            df5.to_excel(xls, 'sem index 5')

    def mapper(self):
        mapa = ''