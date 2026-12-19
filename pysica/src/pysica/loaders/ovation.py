import odm
from utils import *
import os
import odm
import logging
import mongoengine as me
logging.basicConfig(level=logging.DEBUG)


class Loader(object):
    def __init__(self):
        me.disconnect()
        me.connect()
        self.origin_name = 'OVATION'
        self.data_origin = odm.DataOrigin.objects(name__contains=self.origin_name).first()
        pass
        
    @db_init
    def read_file(self):
        logging.info("Importando arquivo do Ovation")
        caminhos = [OVATION_DIR]
            
        for caminho in caminhos:
            arquivos = os.listdir(caminho)
            for arquivo in arquivos:
                print(arquivo)
                #TODO: encode pro arquivo ovation. Abrir com Pandas sem precisar de tratamento externo
                df_raw = pd.read_csv(caminho+arquivo, sep='\t', encoding='UTF-16LE')
                #df_raw.dropna()
                dict_dados = df_raw.to_dict()
                chaves = dict_dados.keys()
                #chaves = df_raw.columns
                df_raw['date'] = pd.to_datetime(df_raw.iloc[:,0].str.strip(), format="%m/%d/%Y %H:%M:%S.000 %p")
                
                for chave in chaves:
                    if chave == 'Date/Time': continue
                    tagname = chave.split('@')[0]
                    print(tagname)
                    tag = odm.Tag(name=tagname, original_name=chave, data_origin=self.data_origin )
                    tag.save()
                    tagvar = odm.TagVar(tag=tag, name='val', original_name=chave, unit=None, mea_unit=None, data_origin=self.data_origin)
                    tagvar.save()

                    df = df_raw.drop('Date/Time', axis=1)

                    df2 = pd.pivot_table(df[[chave, 'date']], index='date').reset_index()

                    df2 = df2.resample("{}S".format(RESAMPLE_TIME), on='date', convention='end').agg(['mean', 'min', 'max', 'first', 'last', 'count'])
                    #df2 = df2.resample("{}S".format(RESAMPLE_TIME), on='date').agg(['mean', 'min', 'max', 'first', 'last', 'count', 'median'])
                    df3 = df2[chave].reset_index()
                    #print(df3)
                    list_values = []
                    def insert_ov(row):
                        #print(row.name, row['date'])            
                        try:
                            data = pd.to_datetime(row['date'])
                            list_values.append(odm.Values(
                                val=row['mean'], date=data, tag_var=tagvar, minv=row['min'], 
                                maxv=row['max'], openv=row['first'], closev=row['last'], size=row['count']))     
                        except Exception as e:
                            print(e, row)
                            pass
                    df3.apply(insert_ov, axis=1)
                    a = odm.Values.objects.insert(list_values)
