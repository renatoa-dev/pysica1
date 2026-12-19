
from pysica.utils import *
import os
import pysica.odm as odm
import logging
import mongoengine as me
from pysica.constantes import *

logging.basicConfig(level=logging.DEBUG)


class Loader(object):
    def __init__(self, **kwargs):
        me.disconnect()
        me.connect(db=MONGO_DATABASE)
        self.origin_name = 'SICA_TXT'
        self.data_origin = odm.DataOrigin.objects(name=self.origin_name).first()
       
    def get_sica_tags(self, file_path): 
        pass

    def read_file(self, file_path):
        logging.info("Lendo "+file_path)
        # name, description, mea_unit, date, value, status 
        colspec = [(0,7), (8, 59), (59,70),(70,90), (91,116), (116,-1)]
        df = pd.read_fwf(file_path, encoding = 'ISO-8859-1', colspecs=colspec)

        # limpando e arrumando as colunas
        colunas_raw = df.columns
        colunas_novas = ['name', 'description', 'mea_unit', 'date', 'val', 'status']
        var_lidas = ['val', 'status']
        dict_colunas = {}
        for velha, nova in zip(colunas_raw, colunas_novas):
            dict_colunas.update({velha:nova})
        df = df.rename(dict_colunas, axis=1)
        df['date'] = pd.to_datetime(df['date'])
        names = df['name'].unique()

        #df2 = pd.pivot_table(df, columns=['name', 'val', 'status'], index='date')
        #df2 = pd.pivot_table(df, columns='name', index='date', values=['val', 'status'])
        #df2 = df2.reset_index().resample("{}S".format(resample_time), on='date').agg(np.mean)
        
        for name in names:
            logging.info("Lendo tag {}".format(name))
            tag = odm.Tag.objects(name = name, data_origin = self.data_origin).first()
            valor = odm.TagVar.objects(tag = tag, name='VALOR').first()
            status = odm.TagVar.objects(tag = tag, name='STATUS').first()          
            filtro = df['name'] == name
            df2 = pd.pivot_table(df[filtro], index='date', values=var_lidas).reset_index()
            df2 = df2.resample("{}S".format(RESAMPLE_TIME), on='date', convention='end').agg(['mean', 'min', 'max', 'first', 'last', 'count'])
            df2 = df2.reset_index()
            list_values = []
            
            def insert_val(row):
                data = pd.to_datetime(row.date)[0]
                val_data = odm.Values(date=data, tag_var=valor, val=row['val']['mean'], 
                    openv=row['val']['first'], closev=row['val']['last'], size=row['val']['count'], 
                    maxv=row['val']['max'], minv=row['val']['min'])
                list_values.append(val_data)

            def insert_status(row):
                data = pd.to_datetime(row.date)[0]
                val_data = odm.Values(
                    val=row['status']['mean'], date=data, tag_var=status, 
                    openv=row['status']['first'], closev=row['status']['last'], 
                    size=row['status']['count'], maxv=row['status']['max'], 
                    minv=row['status']['min'])
                list_values.append(val_data)

            df2.apply(insert_val, axis=1) 
            df2.apply(insert_status, axis=1)
            aaa = odm.Values.objects.insert(list_values)
            logging.info("{} inserido? {}".format(name, str(aaa)))
        return df2
    
    def read_batch(self, dir_path=SICA_IMPORT_DIR):
        logging.info("Importando valores da origem: "+self.origin_name+"...")
        logging.info("SICA_IMPORT_DIR = "+str(dir_path))
        # Ou fazer assim:
        dados_sica = [] 
        for root, dirs, files in os.walk(dir_path):
            for file in files:
                if file.endswith(".txt"):
                     full_path = os.path.join(root, file)
                     logging.info(full_path)
                     self.read_file(full_path)
                     #dados_sica.append(self.read_file(full_path))
        #return pd.concat(dados_sica)
        
    @db_init        
    def read_tagdef(self, arquivo = SICA_TAGFILE):
        logging.info("Importando tags SICA_TXT ...")
        documento = odm.Documento.objects(name = "{}: Base".format(SICA_TAGFILE), data_origin = self.data_origin).first()
        documento.original_name=SICA_TAGFILE
        documento.save()
        df_raw = pd.read_fwf(SICA_TAGFILE, encoding = 'ISO-8859-1')
        def save_tag(l):
            ue_name = l['Unidade_Engenharia']
            tag_name = l["Referencia"]
            description=l['Descricao']
            ue = odm.MeaUnit.objects(name=ue_name).first()
            pint_name = None
            dict_units = {'GRC':'degC', 'KW':'kW', 'MW':'MW', 'KGCM2G':'technical_athmosphere', 'MMHGA':'mmHg', 'ADM':'', 'adm':'', 'KAMP':'kA', 'LPM':'liters per minute', 'AMP':'A', 'KV':'kV', 'MVAR':'MA*V', 'MICROM':'micro*m', 'TMPH':'ton/h', 'KG/L':'kg/l', 'GRC/h':'degC/h', 'FT3H':'ft*3/h','GRF':'degF', 'PC/h':'1/h', 'CMHG':'mmHg/10', 'PSI':'psi','HORA':'h', 'DIA':'day', 'MINUTO':'min'  }
            try:
                pint_name = dict_units[ue_name]
            except:
                pass
            if not ue:
                ue = odm.MeaUnit(name=ue_name, pint_name = pint_name, data_origin = self.data_origin)
                ue.save()
            tag = odm.Tag(name=tagficator(tag_name), original_name=tag_name, description=description, alt_names=[tagficator(l['Codigo_Instrumento'])], data=dict(l), mea_unit = ue, data_origin=self.data_origin, documento=documento) 
            tag.save()
        df_raw.apply(save_tag, axis=1)
        return

        list_tags_sica = df_raw.to_dict('records')
        for ref in list_tags_sica:
            ue_str = ref['Unidade_Engenharia']
            ue = odm.MeaUnit.objects(name=ue_str, data_origin = self.data_origin).modify(upsert=True, set__name=ue_str, set__data_origin=self.data_origin)
            #k={'name':ue_str}
            #coll_mea_unit.update(k, kwargs)
            tag = odm.Tag(name=tagficator(ref["Referencia"]), original_name=ref["Referencia"], description=ref['Descricao'], alt_names=[ref['Codigo_Instrumento']], data=ref, mea_unit = ue, data_origin=self.data_origin, documento=documento) 
            ass = tag.save()
            #print(ass, tag.name, tag.description)

    @db_init
    def create_vars(self):
        logging.info("Criando varíaveis SICA_TXT ...")
        documento = odm.Documento.objects(name__contains= self.data_origin.name+": Base").first()
        # create master vars
        df_tagvar = pd.DataFrame(TAGVAR_SICA_TXT)
        vars_list = df_tagvar.to_dict('records')
        #mea_unit = odm.MeaUnit.objects(name=, values)
        for var in vars_list:
            tagvar = odm.TagVar(name=tagficator(var['name']), original_name = var['name'], unit=var['mea_unit'], description="Variável pai para nomear variável SICA: "+var['name'], data_origin = self.data_origin, documento = documento)
            tagvar.save()
        
        # get tags
        tags = odm.Tag.objects(data_origin=self.data_origin, documento=documento)
        master_tagvar = odm.TagVar.objects(data_origin = self.data_origin, documento=documento)
        for tag in tags:
            for master_var in master_tagvar:
                is_categorical = False
                ue = None
                if master_var['mea_unit'] == 'var':
                    ue = odm.MeaUnit.objects(_id=tag['mea_unit']) #entra a ue do tag
                    unit_name = ue['name']
                elif master_var['mea_unit'] == 'Int':
                    is_categorical = True
                    unit_name = ''
                else:
                    unit_name = master_var['mea_unit']
                description = ''+tag['name']+' - '+tag['description']+' - '+master_var['description']
                tagvar = odm.TagVar(name=master_var['name'], original_name=master_var['original_name'], description = description, tag = tag, alias=[tag['name']], unit=unit_name, mea_unit = ue, data_origin=self.data_origin, categorical = is_categorical, parent_var=master_var)
                tagvar.save()


    