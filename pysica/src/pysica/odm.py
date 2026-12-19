# -*- coding: utf-8 -*-
# 06xxx - E se tivermos somente tabela tag, documento e var para entidades? Redefinir as entidades
# 
#07xxx - Networkx: descobrir como fazer join sem ser um trambolho horrível de código
#08xxx - iniciar as entidades matemáticas: 
#- importante: começar com relações entre vazões e pressões: termohidraulica, escoamentos de gases e líquidos
#- importante: colocar as curvas pra dentro: correções do kit termico, curvas das bombas e válvulas
#- interessante: estabelecer as bases para os plugins


import mongoengine as me
import datetime
import pysica.odm_classes as ocl

import pandas as pd
from mongoengine.queryset.visitor import Q
from bson.objectid import ObjectId
import logging
from pysica.constantes import *
import numpy as np

logging.basicConfig(level=logging.DEBUG)

def completa_nome(col_var_id): 
    tagvar = TagVar.objects(id=ObjectId(col_var_id)).first()
    tag = Tag.objects(id=tagvar['tag']['id']).first()
    data_origin = DataOrigin.objects(id=tag['data_origin']['id']).first()
    nome_completo = ""+data_origin['name']+'.'+tag['name']+'.'+tagvar['name'] + '('+str(tagvar['unit'])+')'
    tagvar['full_name'] = nome_completo
    tagvar.save()
    return nome_completo

class MeaUnit(me.Document):
    name = me.StringField()
    mea_unit_id = me.SequenceField()
    pint_name = me.StringField()
    dimensionality = me.StringField()
    context_list = me.ListField(me.ReferenceField('Context'))
    same_as = me.ReferenceField('MeaUnit')
    #cannonical_id = me.StringField()
    original_id = me.IntField()
    data_origin = me.ReferenceField('DataOrigin')  

class TagVar(me.Document):
    name = me.StringField()
    original_name = me.StringField()
    full_name = me.StringField()
    description = me.StringField()
    tagvar_id = me.SequenceField()
    tag = me.ReferenceField('Tag')
    var = me.ReferenceField('Var')
    unit = me.StringField()
    mea_unit = me.ReferenceField(MeaUnit)
    alias = me.ListField(me.StringField())
    value_ranges = me.DictField()
    stats = me.DictField()
    parent_var = me.ReferenceField('TagVar')
    related_vars = me.ListField(me.ReferenceField('TagVar'))
    data_origin = me.ReferenceField('DataOrigin') 
    documento = me.ReferenceField('Documento') 
    categorical = me.BooleanField()
    context_list = me.ListField(me.ReferenceField('Context'))
    meta = {
        'indexes' : ['tag', 'documento', 'data_origin', 'mea_unit', 'context_list']
    }
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    
    
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(TagVar, self).save(*args, **kwargs)
    def add_converted(self, tagvar, name, description, unit=None, tag=None):
        if not tag:
            tag = tagvar['tag']
        new_var = TagVar(name=name, tag=tag, description=description, unit=unit).save()


class Tag(me.Document):
    #tagname = me.StringField()
    name = me.StringField()
    original_name = me.StringField() # sem taguificator
    alt_names = me.ListField(me.StringField())
    tag_id = me.SequenceField()
    original_id = me.IntField()
    description = me.StringField()
    context_list = me.ListField(me.ReferenceField('Context'))
    comment = me.StringField()
    tag_parent = me.ListField(me.ReferenceField('Tag')) 
    tag_same_as = me.ListField(me.ReferenceField('Tag')) 
    tag_related = me.ListField(me.ReferenceField('Tag')) 
    tag_siblings = me.ListField(me.ReferenceField('Tag'))
    tag_master = me.ReferenceField('Tag')
    tag_connections = me.ListField(me.ReferenceField('Tag')) # TODO: esclarecer melhor os campos. [{tag, kind, weight}]
    mea_unit = me.ReferenceField(MeaUnit)
    tag_types = me.ListField(me.StringField())
    data_origin = me.ReferenceField('DataOrigin')
    documento = me.ReferenceField('Documento')
    data = me.DictField()
    kks = me.StringField()
    labels = me.ListField(me.StringField()) # DEPRECATED
    meta = {
        'indexes' : ['name', 'data_origin', 'documento']
    }
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    
    
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(Tag, self).save(*args, **kwargs)

class DataOrigin(me.Document):
    name = me.StringField()
    data_origin_id = me.SequenceField()
    description = me.StringField()
    #related_docs = me.ListField()
    parent = me.ReferenceField('DataOrigin')
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    meta = {
        'queryset_class': ocl.DataOriginQuerySet
        }
    
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(DataOrigin, self).save(*args, **kwargs)

class Documento(me.Document):
    name = me.StringField()
    description = me.StringField()
    text = me.StringField()
    original_name = me.StringField()
    original_id = me.StringField()
    
    alternative_names = me.ListField(me.StringField()) 
    tags = me.ListField(me.ReferenceField('Tag'))
    documento_id = me.SequenceField()
    data = me.DictField()
    metadata = me.DictField()
    #original_content = me.Binary()

    context_list = me.ListField(me.ReferenceField('Context'))
    data_origin = me.ReferenceField('DataOrigin')
    user = me.ReferenceField('User')
    user_roles = me.DictField() # DEPRECATED
    labels=me.ListField()
    sector = me.ReferenceField('Sector')
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    revision = me.StringField() 
    #creation_date = me.DateTimeField()
    #modification_date = me.DateTimeField()
    date_events = me.DictField() # DEPRECATED
    #dates = me.DictField()
    
    meta = {
        'indexes' : ['user', 'sector', 'tags', 'data_origin', 'context_list']
    }

    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(Documento, self).save(*args, **kwargs)


# índice está cheio de lixo, esta classe deve ser esvaziada para ser usada somente com variáveis ativas, mantendo bem o índice. 
# refazer sistema de busca na próxima revisão
class Values(me.Document):
    val = me.FloatField()
    openv = me.FloatField()
    closev = me.FloatField()
    minv = me.FloatField()
    maxv = me.FloatField()
    size = me.IntField()
    #cat = me.String
    tag_var = me.ReferenceField(TagVar)
    #tag = me.ReferenceField(Tag)
    date = me.DateTimeField()
    seq = me.SequenceField()

    run = me.ReferenceField('Run')
    meta = {
        'indexes' : ['tag_var']
    }

# Valores temporais devem ser sincronizados no array    
class ArrayVal(me.Document):
    values = me.ListField(me.FloatField())
    tag_var = me.ReferenceField('TagVar')
    interval = me.IntField()
    start = me.DateTimeField()
    end = me.DateTimeField()
    meta = {
        'indexes' : ['tag_var']
    }

# ligado/desligado, status, etc
class CategoryVal(me.Document):
    val = me.StringField()
    tag_var = me.ReferenceField('TagVar')
    doc_var = me.ReferenceField('Documento')
    date = me.DateTimeField()
    meta = {
        'indexes' : ['tag_var', 'doc_var']
    }

class EventVal(me.Document):
    name = me.StringField()
    description = me.StringField()
    tag_var = me.ReferenceField('TagVar')
    tag = me.ReferenceField('Tag')
    documento = me.ReferenceField('Documento')
    user = me.ReferenceField('User')
    #tag_var = me.ReferenceField('TagVar')
    context_list = me.ListField(me.ReferenceField('Context'))
    date = me.DateTimeField()
    date_start = me.DateTimeField()
    date_end = me.DateTimeField()
    meta = {
        'indexes' : ['tag', 'documento', "tag_var", 'context_list']
    }

    
# DEPRECATED    
class SearchDate(me.Document):
    name = me.StringField()
    description = me.StringField()
    start = me.DateTimeField()
    end = me.DateTimeField()
    interval = me.IntField()
    fill_na = me.StringField()   

class Dataset(me.Document):
    name = me.StringField()
    dataset_id = me.SequenceField()
    description = me.StringField()
    #data_origin = me.ReferenceField(DataOrigin)
    tag_list = me.ListField(me.ReferenceField('Tag'))
    var_list = me.ListField(me.ReferenceField('TagVar'))
    doc_list = me.ListField(me.ReferenceField('Documento'))
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    search_dates = me.ListField(me.ReferenceField(SearchDate)) #TODO: embedded
    meta = {
        #'allow_inheritance' : True,
        'queryset_class': ocl.DatasetQuerySet
    }
    def __init__(self, *args, **kwargs):
        super(Dataset, self).__init__(*args, **kwargs)
        self.df_tags = self.update_df_tags()
        self.data_par = pd.DataFrame()
        self.df_vars = self.update_df_vars()
        self.df_runs = self.get_runs() # TODO: passar
        self.df_origins = self.update_df_origins()
        self.df_docs = self.update_df_docs()
        self.df_values = pd.DataFrame()
        self.info = pd.DataFrame()
        self.dates = self.get_search_dates()
        self.origin_list = []
    
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(Dataset, self).save(*args, **kwargs)
    
    def teste(self, a=0):
        print(a)
        print(self.name)
        
    def update_df_tags(self, fields = ['name', 'description', 'vars']):
        tag_mongo = []
        if len(self.tag_list) == 0: return pd.DataFrame()
        df_tags = pd.DataFrame([tag.to_mongo() for tag in self.tag_list])
        logging.info(df_tags.columns)

        df_origins = pd.DataFrame([o.to_mongo() for o in DataOrigin.objects(id__in=df_tags['data_origin'].unique())])
        self.df_tags = pd.merge(df_tags, df_origins, left_on='data_origin', right_on='_id', suffixes=('','_data_origin'))
        #self.df_tags = pd.DataFrame(tag_mongo, orient='index')
        #self.data_tags['mea_unit_name'] = None
        #self.data_tags['data_origin']
        #self.data_tags['total_vars'] = None
        #self.df_tags = df_tags
        return self.df_tags
    
    def update_df_vars(self):
        self.df_vars = pd.DataFrame([var.to_mongo() for var in self.var_list])
        try:
            self.df_vars = pd.merge(self.df_vars, self.df_tags, left_on='tag', right_on='_id', suffixes=('', '_tag'))
            def get_mu(l):
                a = MeaUnit.objects(id=l['mea_unit']).first().name if l['mea_unit'] is not np.nan else None
                if a == None: print(l['name_tag'])
                return a

            self.df_vars['mu'] = self.df_vars.apply(get_mu, axis=1)
            #self.df_vars['mu'] = self.df_vars['mea_unit'].apply(lambda l: UNITS_TO_PINT[MeaUnit.objects(id=l).first().name] if l is not np.nan else None )
        except Exception as e:
            logging.warning(e)
        #self.data_vars['tag_name'] = pd.Series(Tag.objects(_id=self.data_vars['tag']).first())
        #self.data_vars['tag_name'] = self.data_vars['tag'].apply(lambda row: Tag.get(_id=row)['name'])
        #self.data_vars['data_origin_name'] = self.data_vars['tag'].apply(lambda row: DataOrigin.get(_id=row)['name'])
        return self.df_vars
    
    def update_df_origins(self, objt = 'tag'):
        self.df_origins = None
        if objt == 'tag' and len(self.df_tags) > 0:
            self.df_origins = pd.DataFrame([o.to_mongo() for o in self.df_tags['data_origin']])
        if objt == 'var' and len(self.df_vars) > 0:
            self.df_origins = pd.DataFrame([o.to_mongo() for o in self.df_vars['data_origin']])
        return self.df_origins
    
    def update_df_docs(self):
        doc_mongo = []
        for doc in self.doc_list:
            print(doc.name, doc.data_origin, doc.data_origin.name) 
            #tag.update({'data_origin_name' : tag.data_origin.name, 'mea_unit_name':tag.mea_unit.name})
            try:
                doc_mongo.append(doc.to_mongo().update({'data_origin_name' : doc.data_origin.name, 'tag_name':doc.tag.name}))
            except Exception as e:
                print(e)
                doc_mongo.append(doc.to_mongo())
        self.df_docs = pd.DataFrame([doc for doc in doc_mongo])
        return self.df_docs

    def get_info(self):
        self.info = pd.DataFrame.from_dict(self._data, orient='index')
        return self.info
    
    def get_runs(self):
        pass
    
    # DEPRECATED
    def save_tagvars(self):
        self.var_list = list(self.data_vars['_id'])
        self.save()
    
    def get_search_dates(self):
        sd = pd.DataFrame([date.to_mongo() for date in self.search_dates])
        self.dates = sd
        return self.dates
    
    def load_values(self, search_date_pos = 0, fill = False):
        self.df_values = pd.DataFrame([v.to_mongo() for v in Values.objects(tag_var__in = self.df_vars['_id'])])
        values = pd.merge(self.df_values, self.df_vars[['_id','name', 'name_tag', 'mu']], left_on='tag_var', right_on='_id', suffixes=('','_var'))
        #if not self.dates or self.dates.empty(): 
        #   raise Exception("sem intervalo definido")
        qf = Q(tag_var__in=self.df_vars["_id"]) & Q(date__gte=self.dates['start'][search_date_pos]) & Q(date__lte=self.dates['end'][search_date_pos])
        values = Values.objects(qf)
        self.df_values = values
        return self.df_values    
        values_list = [val.to_mongo() for val in values]
        if fill:
            filled_vars = [v for v in list(set(values.values_list('tag_var')))]
            empty_vars = [v for v in self.var_list if v not in filled_vars]
            for var in empty_vars:
                val = Val(val=None, tag_var = var, date=None, full_name=None)
                values_list.append(val.to_mongo)
        #values_list = [{'date':val['date'], 'val':val['val'], 'tag_var':val['tag_var']['description']} for val in values]
        dfval = pd.DataFrame(values_list)
        print(dfval['full_name'])
        df2 = pd.pivot_table(dfval, columns='full_name', index='date')
        #colunas_novas = [completa_nome(ind[1]) for ind in df2.columns]
        colunas_novas = [ind[1] for ind in df2.columns]
        df2.columns=colunas_novas
        print(df2.columns)
        df2 = df2.reset_index().resample('{}S'.format(self.dates['interval'][search_date_pos]), on='date').mean()
        self.values = df2
        return self.values
    
    def insert_tags(self, list_tag_ids = [], tags=None):
        if not tags:
            tags = Tag.objects(id__in=list_tag_ids)
        print(self.name)
        lista = list(self.tag_list)
        print(lista)
        lista = lista + list_tag_ids
        print(lista)
        self.tag_list = Tag.objects(id__in=lista)
        self.save()
        
    def populate_tag_list(self, list_tagnames): 
        list_tag_ids = []
        for name in list_tagnames:
            tags = Tag.objects((Q(name__icontains=name)|Q(original_name__contains=name))|Q(description__contains=name))
            #print(tags.values_list('name'))
            #new_tag_ids = list(tags.values_list('id'))
            new_tags = list(tags)
            #print(new_tag_ids, type(new_tag_ids))
            list_tag_ids = new_tags + list_tag_ids
        self.tag_list = list(set(list_tag_ids))
        return self.tag_list
    
    def populate_var_list(self, list_varnames=None, origem_list = None):
        #list_var = ['CXI6748', 'GOV1', 'GOV2', 'GOV3', 'GOV4', 'PI4695', 'PI4696', 'PI484', 'PI485', 'PI486', 'PIR08', 'PIR-08', '']
        if(origem_list):
            origens = DataOrigin.objects(name__in=origem_list)
        else:
            origens = DataOrigin.objects()
        variaveis = []
        if list_varnames:
            for var in list_varnames:
                variaveis= variaveis + list(TagVar.objects(tag__in=self['tag_list'], description__contains=var, data_origin__in=origens) )
        else: 
            variaveis = list(TagVar.objects(tag__in=self['tag_list'], data_origin__in=origens) )
                
        self['var_list'] = list(set(variaveis))
        return self['var_list']

    # datas(dates) devem ser marcados como [start, end, interval_s]
    def set_date(self, list_date, name='', description=''):
        fdia = lambda s: datetime.datetime.strptime(s, '%Y-%m-%d %H:%M:%S')  
        #list_date = ['2022-09-22 00:00:00', '2022-09-23 00:00:00', 5]
        #description = "Teste dia 29/10/2022 5 min, 1 dia"
        start = fdia(list_date[0])
        end = fdia(list_date[1])
        interval = list_date[2]
        #interval = datetime.timedelta(minutes=dates[2]).seconds
        #search_dates = [{'start':datetime.datetime}]
        new_date = SearchDate(start=start, end = end, interval = interval, name=name, description=description).save()
        #aaa.save()
        #self.search_dates = 
        #self.update(push__search_dates = new_date)
        self.search_dates = [new_date]
    
    def filtro(self, exclude_list):
        filtro = (~ self.data_vars['description'].str.contains('\$') )& (~ self.data_vars['description'].str.contains('rabalho') )
        self.data_vars = self.data_vars[filtro]
        return self.data_vars
    
    # DEPRECATED: a responsabilidade de buscar detalhes ficará or conta de cada classe no futuro 
    def full_data_vars(self):
        # prara odm
        self.data_vars['tag_name'] = None
        self.data_vars['data_origin_name'] = None
        self.data_vars['mea_unit_name'] = None
        def fname(row): 
            name = None
            origin = None
            try: 
                tag = Tag.objects(id=row['tag']).first()
                #print(tag['name'], tag['data_origin']['name'])
                name = tag['name']
                origin = tag['data_origin']['name']
                mea_unit = MeaUnit.objects(id = row['mea_unit']).first()['name']
                print(name, origin, mea_unit)
            except Exception as e:
                name = None      
                origin = None
                tag = None
                mea_unit = None
                print(e)
                print(row)
            #dorigin = tag['data_origin']['name']
            #row['tag_name'] = name
            #row['data_origin_name'] = origin
            #print(row['data_origin_name'])
            #print(name, origin)
            return name, origin, mea_unit
        #df['tag_name'], df['data_origin_name'] = df.apply(fname, axis=1)
        a = self.data_vars.apply(fname, axis=1)
        #return a
        #df['tag_name'] = df['tag'] 
        self.data_vars['tag_name'] = a.apply(lambda row: row[0])
        self.data_vars['data_origin_name'] = a.apply(lambda row: row[1])
        self.data_vars[' mea_unit_name'] = a.apply(lambda row: row[2])
        return self.data_vars
    #TODO: 
        
    def full_data_tags(self):
        # prara odm
        self.data_tags['mea_unit_name'] = None
        self.data_tags['data_origin_name'] = None
        self.data_tags['total_vars'] = None
        def fname(row): 
            name = None
            origin = None
            mea_unit = None
            total_vars = 0
            
            try: 
                name = row['name']
                origin = DataOrigin.objects(id = row['data_origin']).first()['name']
                mea_unit = MeaUnit.objects(id = row['mea_unit']).first()['name']
                total_vars = TagVar.objects(tag=row['_id']).count()
            except Exception as e:
                name = None      
                origin = None
                tag = None
                mea_unit = None
                total_vars = 0
                print(e)
                print(row)
            try:
                origin = DataOrigin.objects(id = row['data_origin']).first()['name']
            except:
                pass
            #row['tag_name'] = name
            #row['data_origin_name'] = origin
            #print(row['data_origin_name'])
            #print(name, origin)
            return name, origin, mea_unit, total_vars
        #df['tag_name'], df['data_origin_name'] = df.apply(fname, axis=1)
        a = self.data_tags.apply(fname, axis=1)
        #return a
        #df['tag_name'] = df['tag'] 
        self.data_tags['tag_name'] = a.apply(lambda row: row[0])
        self.data_tags['data_origin_name'] = a.apply(lambda row: row[1])
        self.data_tags['mea_unit_name'] = a.apply(lambda row: row[2])
        self.data_tags['total_vars'] = a.apply(lambda row: row[3])
        return self.data_tags
    
    
    def update_var_list(self, source="dataframe"):
        if source == "dataframe":
            self.var_list = list(self.df_vars['_id'])
            
        if source=="tag_list":
            self.var_list = list(TagVar.objects(tag__in=self['tag_list']))

        return self.var_list    
        #self.save()

    def update_tag_list(self, source="dataframe"):
        if source=="dataframe":
            self.tag_list = list(self.df_tags['id'])
        if source == "doc_list": 
            #connections = Connection.objects(Q(doc_list__in))
            pass
        return self.tag_list

    def update_doc_list(self):
        self.doc_list = list(self.df_docs['id'])
  
#class PropVar(me.Document):


#        
class PropVal(me.Document):
    tag_var = me.ReferenceField(TagVar)
    val = me.FloatField()
    mea_unit = me.ReferenceField('MeaUnit')
    date = me.DateTimeField()


# FUTURE: sublasse dos valores 
'''
class ParVal(Values):
    tag = me.ReferenceField(Tag)
    val = me.FloatField()
    mea_unit = me.ReferenceField('EngUnit')
  '''

  
# Descrição dos componentes    
class Component(me.Document):
    name = me.StringField() 
    description = me.StringField()
    related_docs = me.ListField()
    data = me.DictField()
    component_id = me.SequenceField()
    list_tags = me.ListField(me.ReferenceField('Tag'))
    meta = {}



class Run(me.Document): # compatibilidade com Vali para conversão
    run_id = me.SequenceField()
    date = me.DateTimeField()
    PDB = me.StringField()
    version = me.StringField()
    original_id = me.IntField()
    values = me.DictField()
    # TODO: procurar as propriedades do run na lista de tags e inserir tudo aqui em forma embedded
    # TODO: runs descreve todos os casos de um modelo
# upload das curvas. Estender odm.Values?? Ou melhor, estender uma classe genérica de relacionamento entre variáveis, que tal?

class VarRelation(me.Document):
    name = me.StringField()
    description = me.StringField()
    var_relation_id = me.SequenceField()
    tag_var_list = me.ListField(me.ReferenceField(TagVar))
    values_list = me.ListField(me.ListField()) # var_id: list_values  -- deve corresponder cada posição!
    model = me.DictField() # scipy notation tupla_vars: function JSON. Ordem da tupla: (y, x0)
    context_list = me.ListField(me.ReferenceField('Context'))
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())


    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(VarRelation, self).save(*args, **kwargs)
    
class ConnectionPort(me.Document):
    tag = me.ReferenceField('Tag')
    tag_var = me.ReferenceField('TagVar')
    user  = me.ReferenceField('User')
    sector = me.ReferenceField('Sector')
    documento = me.ReferenceField('Documento')
    name = me.StringField()
    context_list = me.ListField(me.ReferenceField('Context'))
    connection_port_id = me.SequenceField()
    weight = me.FloatField()
    connection = me.ReferenceField('Connection')
    meta = {
        'indexes' : ['connection', 'tag_var', 'tag', 'documento', 'user', 'sector']
    }

class Connection(me.Document):
    name = me.StringField()
    description = me.StringField()
    connection_id = me.SequenceField()
    context_list = me.ListField(me.ReferenceField('Context'))
    labels = me.ListField(me.StringField()) # DEPRECATED tipos de conexão: belongs to, related to, stream, etc
    connection_ports = me.ListField(me.ReferenceField(ConnectionPort) )
    val = me.FloatField()
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    meta = {
        'indexes' : ['connection_ports', 'context_list']
    }
    tag_ports = me.ListField(me.ReferenceField('ConnectionPort'))
    tag_list = me.ListField(me.ReferenceField('Tag'))
    var_list = me.ListField(me.ReferenceField('TagVar'))
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(Connection, self).save(*args, **kwargs)
    

    

# TODO: it must be = tem que ser um tag
class Sector(me.Document):
    name = me.StringField()
    original_name = me.StringField()
    description = me.StringField()
    sector_id = me.SequenceField()
    data_origin = me.ReferenceField('DataOrigin')
    data = me.DictField()
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    context_list = me.ListField(me.ReferenceField('Context'))
    meta = {
        'indexes' : ['data_origin']
    }
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(Sector, self).save(*args, **kwargs)


class User(me.Document): # unifica person
    name = me.StringField()
    original_name = me.StringField()
    description = me.StringField()
    alt_names = me.ListField(me.StringField())
    user_id = me.SequenceField()
    data = me.DictField()
    sector = me.ReferenceField('Sector')
    data_origin = me.ReferenceField('DataOrigin')
    context_list = me.ListField(me.ReferenceField('Context'))
    labels = me.ListField(me.StringField())
    meta = {
        'indexes' : ['sector', 'data_origin', 'context_list']
    }
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(User, self).save(*args, **kwargs)


# substitui tipos, labels e roles. Dá sentido a portas, conexões, usuários, etc
class Context(me.Document):
    name = me.StringField()
    original_name = me.StringField()
    description = me.StringField()
    alt_names = me.ListField(me.StringField())
    context_id = me.SequenceField()
    best_for = me.ListField(me.StringField())
    similar_context = me.ReferenceField('Context')
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(Context, self).save(*args, **kwargs)

class Var(me.Document):
    name = me.StringField()
    description = me.StringField()
    mea_unit = me.ReferenceField('MeaUnit')
    unit = me.StringField() 
    pint_unit = me.StringField() 
    alternate_units = me.ListField(me.ReferenceField('MeaUnit'))
    dimensionality = me.StringField() 
    parent = me.ReferenceField('Var') 
    created_at = me.DateTimeField()
    modified_at = me.DateTimeField(default=datetime.datetime.now())
    
    def save(self, *args, **kwargs):
        if not self.created_at:
            self.created_at=datetime.datetime.now()
        self.modified_at = datetime.datetime.now()
        return super(Var, self).save(*args, **kwargs)

class Mapper(me.Document):
    name = me.StringField()
    description = me.StringField()
    patterns = me.ListField(me.StringField()) # regex relacionadora
    _cls = me.StringField()
    file = me.StringField()
    table = me.StringField()
    data_origin = me.ReferenceField(DataOrigin)
    metadata = me.DictField() # file, sheet, 
    #map = me.ListField(me.DictField())
    map = me.DictField()

    """
Context: exemplos


estado: atualizado/desatualizado, ligado/desligado, falhado, confiável, degradado, status, operacional, cancelado, aprovado
relação: pai, filho, container, trem_paralelo (gêmeo, sibling), substituto/anterior, original, projeto, operação
processo: in, out, instrumento/medição, sinal, condução 
conexão: stream, correspondência/igualdade, configuração, posição, pertence, contém,       
evento/acontecimento: notificação, partida, parada, acidente/falha, visita, inicio, fim, conclusão, previsão, emissão, instalação, interrupção, cancelamento, medição, revisão, atualização, remoção, prazo, vencimento, remoção
tag/tag_var: calculo, projeto, operação, medição, parâmetro, variável, status, posição
documento/doc_var: status, revisão, tipo, segurança
user: criação/concepção, emissão, verificação, aprovação, solicitação, visto, coordenação, apoio/participante, responsável/encarregado, executor 
user/setor: funcionário, terceirizado, contratado, prestador, temporário 
conexão/substância: compatível, inflamável, composição
substância/variável: ponto de fusão, ebulição, composição, propriedades físicas em geral, meia-vida, origem
conexão/substância: reações, compatibilidade, composição
documento: especificação, suporte, fluxograma, esquemático, relatório, descrição, manual, isométrico, planta, apostila, procedimento, configuração:(SIT, PMD, lista seletiva, PM:(PMP, PPP, PMI ), LM, LV,LSPR), folha, experiência operacional, evento, cálculo, memorial, mapa, mapa bd, lt, req, po, fase     
documento/documento: revisão, folha, referência, tarjado   
disciplina: processo, mecânica, instrumentação, elétrica, química, civil, manutenção, operação, tubulação, administrativo, 
modelo: tabela, gráfico, cálculo, função, equação, curva, software, controle, dinâmico, ML, pattern/classificação, estatístico/estimado, estado/termodinâmico, reconciliação, otimização
variável: número, categoria, temperatura, pressão, vazão mássica, vazão molar, vazão volumétrica, composição, força, tensão, Cv, quantidade, posição, nível, radiação, comprimento, diâmetro, área, volume, energia, capital/custo, energia_específica, entalpia_específica  
categoria: status, 
setor: departamento/gerência, superintendência, assessoria, diretoria, fabricante, prestador, governo, ong, fornecedor, transportador
componente: bomba, trocador, tubo, válvula, visor, instrumento, relé, turbina, separador, tanque, suporte, controlador, compressor, pressurizador, reator, gerador, excitatriz, transmissor  
material: parafuso, bucha, rosca, ferramenta, tubo, sobressalente
arquivo: caminho, extensão, planilha, diagrama   
modo: produção, teste, elaboração, experimento, exemplo
texto: descrição, razão, assunto, sugestão, título  
tag: instrumento, componente, sistema, segurança    


    """