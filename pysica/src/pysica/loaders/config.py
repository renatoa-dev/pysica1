'''
import odm

import os
import odm

'''

#from typing import Any
import mongoengine as me
import openpyxl
import logging


from pysica.constantes import *

from pysica.utils import tagficator
import datetime
import pysica.odm as odm
import pandas as pd
from pysica.loaders.base_loader import BaseLoader
from mongoengine.queryset.visitor import Q


class configA1ExcelLoader(BaseLoader):
    def __init__(self, **kwargs) -> None:
        #valid = ['database', 'file']
        #self.database = MONGO_DATABASE
        #self.file_type = 'excel'
        #self.origin_name = 'CONFIG_A1'
        #self.file_path = CONFIG_FILE
        #self.map_file_path = CONFIG_MAPA
        #self.sheets = kwargs.get('sheets')
        logging.basicConfig(level=logging.DEBUG)
        super().__init__(**kwargs)

    def read_file(self, **kwargs):
        logging.debug(f"Iniciou leitura {self.file_path}")
        logging.debug(f"{__class__}")
        super().read_file(**kwargs)
        
    def excel_reader(self):
        logging.debug(__name__)
        logging.debug(self.file_path)
        super().excel_reader()
        
    def process_df(self, df):
        # para o caso que precise de alguma limpeza
        pass
    
    def create_map(self, type = 'excel_multiplo_horizontal', name_prefix = 'Map -- ', index_col = None):
        #logging.basicConfig(level=logging.INFO)
        if not self.map_file_path: raise Exception("Mapa não encontrado")
        valid_fields = ['campo', 'contextos', 'elementos'] 
        list_mappers = []
        if type == 'excel_multiplo_horizontal':
            index_col = [0, 1, 2]
            with pd.ExcelFile(self.map_file_path) as xls: 
                df_mapa = pd.read_excel(xls, index_col=index_col)
            df_mapa = df_mapa.T

            cols = df_mapa.columns
            #logging.info(tabelas)
            arquivos = cols.get_level_values(0)
            tabelas = cols.get_level_values(1)
            inserted = []
            for arq in arquivos:
                logging.debug(arq)
                for tab in tabelas:
                    try:
                        df = df_mapa[arq][tab]
                    except Exception as e:
                        logging.debug((arq, tab, e,))
                        continue
                    i = (arq, tab,)
                    if i in inserted:
                        logging.debug(str(i)+' já salvo!')
                        continue
                    else:
                        inserted.append((arq, tab,))
                    
                    #x = df_mapa.loc[:, arq, ]
                    map = {}
                    for c in df.columns:
                        if c not in valid_fields: 
                            logging.warning("campo {} inválido".format(c))
                        map.update({str(c):list(df[c])})
                    logging.debug(map)

                    mapa = odm.Mapper(name=name_prefix+''+tab, file=self.map_file_path, table=tab, data_origin=self.data_origin, map=map)
                    ii = mapa.save()
                    logging.info("Salvou "+str(ii.name))
                    list_mappers.append(ii)
        return list_mappers

    def get_map(self, **kwargs):
        return super().get_map(**kwargs)
    

    def save_dfs(self):
        logging.info(f"iniciando salvamento ou salvação{__name__} {__class__}")
        for k, df in self.dict_dfs.items():
            logging.debug(k)
            logging.debug(df.head(2))
            filepath, table = k
            mapper = odm.Mapper.objects(table=table, file=self.map_file_path, data_origin=self.data_origin).first()
            logging.debug(f"Maper: {mapper.name}")
            df.apply(self.apply_map_save, axis=1, args=(mapper,))

    def apply_map_save(self, linha, mapper):
        #elementos principais do mapper
        table_suffix = tagficator(mapper.table)
        df_map = pd.DataFrame(mapper.map)

        # instancia o documento para salvar depois
        doc = odm.Documento()

        # name, original name
        # pega todos os campos que tenham contexto name
        list_names = self.get_element('name', mapper, linha)
        name = "_".join(list_names)
        doc.name = table_suffix+'__'+name if table_suffix else name
        doc.alternative_names = list_names
        logging.debug(f"Name: {doc.name}; Alternative names: {doc.alternative_names}")

        doc.description = self.get_element('description', mapper, linha, False)
        doc.original_name = self.get_element('original_name', mapper, linha, False)
        doc.text = self.get_element('text', mapper, linha)
        '''
        
        #original name
        campos_original_name = df_map[df_map['elementos'].str.contains('original_name', na=False)]['campo']
        doc.original_name = str(linha.get(campos_original_name.iloc[0]))
        logging.debug(doc.original_name)
        
        # description
        #doc.description = mapper.get('description', linha)
        campos_description = df_map[df_map['elementos'].str.contains('description', na=False)]['campo']
        doc.description = str(linha.get(campos_description.iloc[0])) #falhou PAET
        logging.debug(doc.description)
        list_description = [doc.description, '\n']
        '''

        df_textos = df_map[df_map['elementos'].str.contains('texto', na=False)]
        logging.debug(df_textos)
        list_textos = [doc.description]
        df_textos['campo'].apply(lambda l: list_textos.append(str(linha[l])))
        doc.text = "\n\n------\n\n".join(list_textos)
        logging.debug(doc.text)


        # tag
        '''
        #tags, tag_ports = mapper.get('Tag', linha)
        df_tags = df_map[df_map['elementos'].str.contains('Tag', na=False)]
        list_tags = []
        list_tagports = []
        def get_tags(l):
            logging.debug(l)
            logging.debug(linha[l['campo']])
            info = str(linha[l['campo']])
            list_contextos_names = l['contextos'].split(',')
            list_contextos_names = [aa.strip() for aa in list_contextos_names]
            contextos = []
            tags = odm.Tag.objects((Q(name__contains=tagficator(info)) | Q(original_name=info) )&Q(data_origin=self.data_origin))
            if tags and len(tags) > 0:
                logging.debug(f"Total tags found: {len(tags)}")
                tag = tags[0]
            else:
                tag = odm.Tag(name = tagficator(info), original_name = info, data_origin = self.data_origin)
            for cn in list_contextos_names:
                ctx = odm.Context.objects(name=cn).first()
                if not ctx: ctx = odm.Context(name=cn)
                contextos.append(ctx)
            list_tagports.append(odm.ConnectionPort(tag=tag, context_list=contextos))
            list_tags.append(tag)

        df_tags.apply(get_tags, axis=1)
        logging.debug(doc)
        # para cada elemento tipo Tag no mapa, o mapper tem que pegar o campo correspondente, verificar se o tag já existe
        # se o tag já existe, salvar os contextos no tag
        # se o tag não existe, criar um novo tag com os contextos  
        # no final, deve-se criar um vínculo entre os elementos usando as portas
        # todos os elementos já devem vir com o contexto
'''

        # user
        #users, user_ports = mapper.get('User', linha, mapper)
        list_users, list_userports = self.get_element('User', mapper, linha)
        logging.debug(f"Users: {list_users} --- Ports: {list_userports}")


        # documentos
        list_docs, list_docports = self.get_element('Documento', mapper, linha)
        logging.debug(f"Docs: {list_docs} --- Ports: {list_docports}")
        
        # sectors
        list_sectors, list_sectorports = self.get_element('Sector', mapper, linha)
        logging.debug(f"Sector: {list_sectors} --- Ports: {list_sectorports}")

        # Com as ProVal tem que ser um algorítimo diferente

        # events
        # chunks (para uso futuro de LLMs)

        # salva a porra toda

        conn = odm.Connection()

        pass

    def import_data(self):
        self.create_map()
        self.read_file()
        self.save_dfs()

    def __str__(self):
        return f"class: {__class__} \n    database: {self.database} \n    file_path: {self.file_path}\n    tables: {self.dict_dfs.keys()}"

class Maker(object):
    def __call__(self, type = 'excel', **kwargs):
        
        loaders = {
            'excel': configA1ExcelLoader
            }
        a = self.configure(type)
        a.update(kwargs)
        return loaders[type](**a)
    
    def configure(self, type=None):
        a = {'excel': dict(
            database = MONGO_DATABASE,
            file_type = 'excel',
            origin_name = 'CONFIG_A1',
            sistemas_name = 'SISTEMAS_A1',
            file_path = CONFIG_FILE,
            map_file_path = CONFIG_MAPA,
        )}
        return a[type]
        

        

# tratando as datas:
def int_dt(l):
    try:
        int(l)
    except Exception as e:
        print(e, l)
        return datetime.datetime(1900,1,1)
    return datetime.datetime(1900,1,1) + datetime.timedelta(int(l))
def str_dt(l):
    try:
        return datetime.datetime.strptime(l, "%d/%m/%Y") 
    except Exception as e:
        print(e, l)
        return datetime.datetime(1900,1,1)

'''
def preenche(l, mapa):
    name_map = None
    # TODO: esse mapeamento está uma merda. vamos continuar com o modo manual
    #setattr(l, mapa['name'])
    doctype = mapa['doctype']
    data_origin = mapa['data_origin']
    origin_sistemas = mapa['origin_sistemas']
    name = doctype+"_"+tagficator(str(l[mapa['name']]))
    original_name = str(l[mapa['name']])
    description = str(l[mapa['description']])
    #data_origin = 
    sector_dict = {}
    sector=None
    for k in mapa['sector']:
        col = mapa['sector'][k]
        sector_name = str(l[col])
        sector = None
        if sector_name:
            sector = odm.Sector.objects(name=tagficator(sector_name), data_origin=data_origin).first()
            if not sector: 
                sector = odm.Sector(name=tagficator(sector_name), original_name = sector_name, data_origin=data_origin).save() 
        sector_dict.update({k: sector})
    tag_dict = {}
    for k in mapa['tag_roles']:
        col = mapa['tag_roles'][k]
        n = str(l[col])
        tag = odm.Tag.objects(name=tagficator(n), data_origin=origin_sistemas).first()
        if not tag: 
            tag = odm.Tag(name=tagficator(n), original_name = n, data_origin=data_origin, labels=[k]).save()
        tag_dict.update({k: tag})
    
    users = {}
    for k in mapa['user_roles']:
        col = mapa['user_roles'][k]
        if l[col]:
            username = str(l[col]) 
            user = odm.User.objects(name=tagficator(username), sector = sector, data_origin=data_origin).first()
            if not user:
                user = odm.User(name=tagficator(username), original_name = username, sector=sector, data_origin=data_origin, labels=[k]).save()
        users.update({k:user})
    
    data = l.to_dict()

    dates = {}
    for k in mapa['date_events']:
        col = mapa['date_events'][k]
        time_delta = None
        date = None
        try:
            time_delta = datetime.timedelta(int(l[col]))
            date = datetime.datetime(1900,1,1) + time_delta
        except:
            try:
                date = datetime.datetime.strptime(str(l[col]), "%d/%m/%Y") 
            except Exception as e:
                #print(e, l, col)
                date = None
          
        dates.update({k:date})
    data.update(dates)
    doc = odm.Documento(
            name=name, description = description, data=data, data_origin=data_origin,
            date_events = dates, user_roles = users, sector = sector,
            original_name=original_name)
    doc.save()
    logging.info(name+" salvo" if doc else "não salvou: "+name)

    docs = {}
    for k in mapa['doc_roles']:
        col = mapa['doc_roles'][k]
        if l[col]:
            name = str(l[col]) 
            _doc = odm.Documento.objects(name=tagficator(name), data_origin=data_origin).first()
            if not _doc:
                _doc = odm.Documento(name=tagficator(name), original_name = name, data_origin=data_origin, labels=[k]).save()
            docs.update({k: _doc})

    if doc:
        for k in dates:
            odm.EventVal(name=k, date=dates[k], documento = doc).save()      
       
        ports = []
        ports = ports+[{'name':k, 'tag': tag_dict[k], 'weight':1.0} for k in tag_dict]
        ports = ports+[{'name':k, 'user': users[k], 'weight':1.0} for k in users]
        ports = ports+[{'name':k, 'documento': docs[k], 'weight':1.0} for k in docs]
        ports = ports+[{'name':k, 'sector': sector_dict[k], 'weight':1.0} for k in sector_dict]
        #logging.info(ports)
        conport = []
        for kk in ports:
            try:
                iii = odm.ConnectionPort(**kk)
                conport.append(iii.save())
            except Exception as e:
                logging.warning(e, kk)
        #conport = [odm.ConnectionPort(**kk).save() for kk in ports]
        #logging.info(conport)
        con1 = odm.Connection(
                name=doctype, labels=mapa['labels'].append(doctype), 
                
                connection_ports=conport).save()


        
class Loader(object):
    def __init__(self, **kwargs):
        me.disconnect()
        me.connect(db=MONGO_DATABASE)
        self.origin_name = 'CONFIG_A1'
        self.data_origin = odm.DataOrigin.objects(name=self.origin_name).first()
        self.origin_sistema = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
        self.file_path = CONFIG_FILE
        self.sheets = ["Valvulas A1","SMP A1", "PMP A1", "SMT A1", "PMD A1","SIT A1","PAET A1","PSI A1","ETO A1","PASR A1" ]
        self.sheet_map = {
            "SMP A1": self.read_smp, "SMT A1":self.read_smt, "PMP A1":self.read_pmp, "PMD A1":self.read_pmd,  
            "SIT A1": self.read_sit, "PAET A1": self.read_paet, "PSI A1": self.read_psi,"ETO A1": self.read_eto,
            "PASR A1": self.read_pasr,"Valvulas A1": self.read_lv           
                          }
        self.sheet = None

    def read_file(self, sheets=None):
        
        if not sheets:
            sheets = self.sheets
        for sh in sheets:
            df = None
            with pd.ExcelFile(self.file_path) as xls: 
                df = pd.read_excel(xls, sh) 
                logging.info(sh)
                self.sheet_map[sh](df)
                
        pass
    def read_file2(self):
        self.mapa = CONFIG_MAPA

    def read_lv(self, df):
        mapa={
            'doctype': "VV",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'tag',
            'sector': {},
            'user_roles':{}, 
            'date_events':{'aprovacao': 'DTAPROV', 'implementacao':'DTIMPL', 'remocao':'REMOVDATA', 'encerramento':'PASRENC'},
            'doc_roles': {'fluxograma':'fluxograma', 'identificacao':'ident', 'desenho':'des'},
            'tag_roles': {'tag': 'tag', 'fabricante':'fabricante', 'sistema':'sist', 'tarjado':'fluxograma tarjado', 'pmp':'PMP', 'edificio':'Texto165', 'elevacao':'Elev', 'sala':'Texto169', 'desenho':'des', 'manual_instrucao':'mi'},
            'tag_var_roles': {'classe_nuclear':'cl', 'tamanho':'tam', 'categoria':'cat', 'tipo':'tpval', 'funcao':'Func', 'identificacao':'ident'},
            'description': 'Texto157',
            'labels' : ['LV', 'VV']

        }
        df.apply(preenche, axis=1, args=(mapa,))
        pass

    def read_pasr(self, df):
        mapa={
            'doctype': "PASR",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'PASR',
            'sector': {'responsavel':'ORGAO'},
            'user_roles':{'responsavel':'DNOME'}, 
            'date_events':{'aprovacao': 'DTAPROV', 'implementacao':'DTIMPL', 'remocao':'REMOVDATA', 'encerramento':'PASRENC'},
            'doc_roles': {},
            'tag_roles': {'tag': 'KKS'},
            'tag_var_roles': {'spr_antes':'ALTPROP', 'spr_depois':'SETPROP'},
            'description': 'RAZAO',
            'labels' : ['PASR', 'TAG']

        }
        df.apply(preenche, axis=1, args=(mapa,))
        pass

    def read_eto(self, df):
        mapa={
            'doctype': "ETO",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'ETO',
            'sector': {'solicitante': 'ORGAOSOL', 'responsavel':'ORGAORESP'},
            'user_roles':{'emissor':'AUTORS', 'responsavel':'AUTORR'}, 
            'date_events':{'emissao':'Texto10', 'aprovacao': 'Texto71', 'resposta':'Texto30', 'aprovada':'Texto36', 'encerramento':'Texto75'},
            'doc_roles': {},
            'tag_roles': {'sistema': 'Texto68'},
            'description': 'Texto12',
            'labels':['ETO']

        }
        df.apply(preenche, axis=1, args=(mapa,))

    def read_psi(self, df):
        mapa={
            'doctype': "PSI",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'SEQNUM',
            'sector': {},
            'user_roles':{'emissor':'DNOME', 'analise':'ANALENGGDD'}, 
            'date_events':{'emissao':'EMISSAO', 'aprovacao': 'DTAPRGDD', 'chefe_usina':'DTCHEFUSINA', 'encerramento':'DTENCERR', 'lt':'DTLT'},
            'doc_roles': {'referencia':'REFERENCIA'},
            'tag_roles': {'item': 'ITEMKKS'},
            'description': 'TITULO',
            'labels':['PSI']

        }
        df.apply(preenche, axis=1, args=(mapa,))

    def read_paet(self, df):
        logging.info("\n\nPMD")
        mapa={
            'doctype': "PAET",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'SEQNUM',
            'sector': {'emissor': 'UO'},
            'user_roles':{'responsavel':'Texto100'}, 
            'date_events':{'crou':'DTAPRCROU', 'cnen1': 'DTANCLICEN', 'cnen2':'DTENCCNEN'},
            'doc_roles': {'itens1': 'ITEMET', 'oficio':'OFICIO18', 'crou':'ATACROU', 'caon':'ATACAON', 'itens2':'Texto139'},
            'tag_roles': {'status': 'STATUS'},
            'description': 'TITULO',
            'labels':['PAET']
        }
        df.apply(preenche, axis=1, args=(mapa,))

    def read_pmd(self, df):
        logging.info("\n\nPMD")
        mapa = {
            'doctype': "PMD",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'SEQNUM',
            'sector': {'emissor': 'Texto39', 'analisador': 'Texto45'},
            'user_roles':{'solicitador':'SOLIC', 'emissor': 'NOME_EMISSOR', 'analisador':'NOME_ANALISADOR'}, 
            'date_events':{'criacao':'DTEMISSAO', 'atualizado': 'DTSUPDISC'},
            'doc_roles': {'origem': 'ORIGEM'},
            'tag_roles': {'sistema': 'SISTEMA'},
            'description': 'TITULO',
            'labels':['PMD']
            
        }
        df.apply(preenche, axis=1, args=(mapa,))
    
    def read_smp(self, df):
        logging.info("\n\nSMP")
        
        mapa = {
            'doctype': "SMP",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'SEQSMP',
            'sector': {'setor': 'DORGAO'},
            'user_roles':{'autor':'AUTOR', 'eng_sistema': 'ENGSIST'}, 
            'date_events':{'inicio':'APARTEC', 'encerramento': 'DTENCERRAM'},
            'doc_roles': {'pmp': 'SEQPMP'},
            'tag_roles': {'sistema': 'DSISTEMA'},
            'description': 'DESCRICAO',
            'labels': ['SMP']
        }
        #mapa = {'col_seq': 'SEQNUM', 'date1':'EMISSAO', 'description':'DESCRICAO', 'obs':'OBS', 'sector1':'DORGAO', }

        #data_origin = odm.DataOrigin.objects(name="CONFIG_A1").first()
        
        
        df.apply(preenche, axis=1, args=(mapa,))
        pass

    def read_pmp(self,df):
        mapa = {
            'doctype': "PM",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'SEQNUM',
            'sector': {'setor': 'Texto101'},
            'user_roles':{'coordenador':'NOME'}, 
            'date_events':{'ultima_fase':'MUDFASE'},
            'doc_roles': {'origem': 'NORIGEM', 'referencia':'DOCREF'},
            'tag_roles': {'sistema': 'DSISTEMA', 'disciplina':'DISCIPLINA'},
            'description': 'TITULO',
            'labels':['PMP']
            
        }

        df.apply(preenche, axis=1, args=(mapa,))
    
    def read_sit(self, df):
        mapa = {
            'doctype': "SIT",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'SIT',
            'sector': {'emissor': 'ORGAOEM', 'responsavel':'ORGAO', 'sector1':'Texto187'},
            'user_roles':{'emissor':'DNOME', 'responsavel': 'NOME', 'finalizador':'Texto189'}, 
            'date_events':{'emissao':'MUDFASE', 'aprovacao': 'APROVOP', 'respondido': 'APRRESPCOORD', 'ev1':'APRESPDITE', 'ev2':'APRENCDITE' },
            'doc_roles': {'referencia': 'SEQNUM', 'responsavel':'NOME'},
            'tag_roles': {'sistema': 'Texto187', 'disciplina':'Texto193'},
            'description': 'ASSUNTO',
            'labels':['SIT']
            
        }
        df.apply(preenche, axis=1, args=(mapa,))
        pass


    def read_smt(self, df):
        logging.info("\n\nSMT")
        #mapa = {'user1': 'DNOME', 'date1':'EMISSAO', 'description':'DESCRICAO', 'obs':'OBS', 'sector1':'DORGAO', }
        mapa = {
            'doctype': "SMT",
            'data_origin': self.data_origin,
            'origin_sistemas': self.origin_sistema,
            'name': 'SEQNUM',
            'sector': {'setor': 'DORGAO'},
            'user_roles':{'emissor':'DNOME', 'responsavel': 'Texto116'}, 
            'date_events':{'emissao':'EMISSAO', 'implementacao':'DTIMPLEMENT', 'vencimento':'DTVENCSMT', 'encerramento': 'DTENCERRAM', 'remocao':'DTREMOCAO'},
            'doc_roles': {'lt_impl': 'LTIMPL', 'lt_remoc':'LTREMOC'},
            'tag_roles': {'sistema': 'DSISTEMA'},
            'description': 'DESCRICAO',
            'labels':['SMT']
        }
        #mapa = {'col_seq': 'SEQNUM', 'date1':'EMISSAO', 'description':'DESCRICAO', 'obs':'OBS', 'sector1':'DORGAO', }
        df.apply(preenche, axis=1, args=(mapa,))
        return
        #data_origin = odm.DataOrigin.objects(name="CONFIG_A1").first()
        origin_sistemas = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
        doc_type = "SMT"
        def preenche_smt(l):
            name_map = None
            # TODO: esse mapeamento está uma merda. vamos continuar com o modo manual
            #setattr(l, mapa['name'])
            name = doc_type+"_"+tagficator(str(l[mapa['name']]))
            original_name = str(l[mapa['name']])
            description = str(l[mapa['description']])
            #data_origin = 
            sector_name = str(l[mapa['sector']])
            sector = None
            if sector_name:
                sector = odm.Sector.objects(name=tagficator(sector_name), data_origin=self.data_origin).first()
                if not sector: 
                    sector = odm.Sector(name=tagficator(sector_name), original_name = sector_name, data_origin=self.data_origin).save() 

            tag_dict = {}
            for k in mapa['tag_roles']:
                col = mapa['tag_roles'][k]
                n = str(l[col])
                tag = odm.Tag.objects(name=tagficator(n), data_origin=origin_sistemas).first()
                if not tag: 
                    tag = odm.Tag(name=tagficator(n), original_name = n, data_origin=self.data_origin, labels=[k]).save()
                tag_dict.update({k: tag})
            
            users = {}
            for k in mapa['user_roles']:
                col = mapa['user_roles'][k]
                if l[col]:
                    username = str(l[col]) 
                    user = odm.User.objects(name=tagficator(username), sector=sector, data_origin=self.data_origin).first()
                    if not user:
                        user = odm.User(name=tagficator(username), original_name = username, sector=sector, data_origin=self.data_origin, labels=[k]).save()
                users.update({k:user})
           
           
            #todos dados:
            data = l.to_dict()
            #data.update({k+"_id": users[k].user_id for k in users})
            #data.update(users)
            dates = {}
            for k in mapa['date_events']:
                col = mapa['date_events'][k]
                time_delta = None
                date = None
                try:
                    time_delta = datetime.timedelta(int(l[col]))
                    date = datetime.datetime(1900,1,1) + time_delta
                except:
                    try:
                        date = datetime.datetime.strptime(str(l[col]), "%d/%m/%Y") 
                    except Exception as e:
                        print(e, l, col)
                        date = None
                        
                dates.update({k:date})
            data.update(dates)
            doc = odm.Documento(
                    name=name, description = description, data=data, data_origin=self.data_origin,
                    date_events = dates, user_roles = users, sector = sector,
                    original_name=original_name)
            doc.save()
            logging.info(name+" salvo" if doc else "não salvou: "+name)

            docs = {}
            for k in mapa['doc_roles']:
                col = mapa['doc_roles'][k]
                if l[col]:
                    name = str(l[col]) 
                    _doc = odm.Documento.objects(name=tagficator(name), data_origin=self.data_origin).first()
                    if not doc:
                        _doc = odm.Documento(name=tagficator(name), original_name = name, data_origin=self.data_origin, labels=[k]).save()
                docs.update(_doc)

            if doc:
                big_dict = {}
                big_dict.update(tag_dict)
                big_dict.update(users)
                big_dict.update(docs)
                #big_dict.update({'role':'doc', 'obj':doc, 'weight':1.0, 'cls':doc._cls})
                ports = [{'role':k, 'obj': big_dict[k], 'weight':1.0, 'cls':big_dict[k]._cls} for k in big_dict]
                ports.append({'role':'doc', 'obj':doc, 'weight':1.0, 'cls':doc._cls})
                #ports.update()
                con1 = odm.Connection(
                        name=doc_type, description="Sistema "+str(tag_dict)+" "+doc.name, labels=["DOCUMENTO", doc_type, "SYSTEM"], 
                        val=1.0, tag_list = list(tag_dict.values()), doc_list=[doc], user_list=list(users.values()), sector_list=[sector],
                        ports=ports).save()
        df.apply(preenche_smt, axis=1)

        with pd.ExcelFile(CONFIG_FILE) as xls:
            #i = 2 #SMT
            df = pd.read_excel(xls, i) 
            df.apply(preenche_smt, axis=1)
'''

