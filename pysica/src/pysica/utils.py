import time
import re
from pymongo import MongoClient

import datetime
import pandas as pd

import logging
from iapws import IAPWS97 as agua

from pysica.constantes import *
from pysica.data_generators import ORIGENS # DEPRECATED


# TODO: poderá ser substituído por tqdm no futuro
def db_init(f):
    def wrapper():
        tempo_inicial = time.time()
        f()
        tempo_final = time.time()
        t = tempo_final - tempo_inicial
        logging.info("\nFunção: {0}\nTempo de execução: {1}".format(f.__name__, t))
    return wrapper

def tagficator(tagname):
    # substitui espaços, pontos e marcas por _  
    string = re.sub(r'[\]\[]', "", tagname.strip())
    string = re.sub(r'[\-\./ ]', "_", string)
    return string.upper()

def camel_to_snake(name):
    name = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
    return re.sub('([a-z0-9])([A-Z])', r'\1_\2', name).lower()


# Para uso do pymongo diretamente em utilidades diversas não cobertas pelo odm
class DatabaseManager(object):
    def __init__(self, db_name) -> None:
        client = MongoClient()
        self.db_name = db_name
        self.database = client.get_database(db_name)
        
        #connect(MONGO_DATABASE)

    
    def reset_database(self, database = None):
        if not database: database = self.database
        client = MongoClient()
        client.drop_database(database)
        self.database = client.get_database(self.db_name)
        return self.database
       # client.ne

    # DEPRECATED. usar popular banco com valores padrão    
    def popular_origens(self, pre_origens = ORIGENS):
        coll_origin = self.database.get_collection('data_origin')
        origens_ids = coll_origin.insert_many(pre_origens)
        return origens_ids
    
    def get_db_pymongo(self, database):
        client = MongoClient()
        db = client.get_database(database)
        return db

    def get_origins(self, database):
        client = MongoClient()
        db = client.get_database(database)
        
        coll_tag = db.get_collection('tag')
        coll_origin = db.get_collection('data_origin')
        dados_origins = coll_origin.find()
        origins = []
        for origin in dados_origins:
            query_total_tags = {"data_origin":origin["_id"]}
            total_tags = len(list(coll_tag.find(query_total_tags)))
            origin.update({"total_tags":total_tags})
            origins.append(origin)
        return pd.DataFrame(origins)
    
    def get_tags(self, list_tag_ids = [], list_tag_names = [], list_origin_ids = [], associated_tags = False):
        client = MongoClient()
        db = client.get_database()

        
        coll_tag = db.get_collection('tag')
        coll_ue = db.get_collection('u_e')
        coll_origin = db.get_collection('data_origin')
        coll_tagval = db.get_collection("tag_val")
        
        query_tags = {"$or":[{"name":{"$in":list_tag_names}}, {"_id":{"$in": list_tag_ids}}, {"name":{"$in":list_tag_names}}]}
        if list_origin_ids:
            aaa = {"$and": [{"data_origin":{"$in":list_origin_ids}}]}
            query_tags.update(aaa)
        dados_tags = coll_tag.find(query_tags)
        tags = []
        for tag in dados_tags:
            #print(tag)
            ue = coll_ue.find_one({"_id":tag['ue']})
            origin = coll_origin.find_one({"_id":tag['data_origin']})
            total_values = len(list(coll_tagval.find({"tag":tag["_id"]})))
            tag.update({'ue':ue['name'], 'origin_name':origin['name'], 'total_values':total_values})
            tags.append(tag)
      
        return pd.DataFrame(tags)
    
    
    def get_tag(self, tag_id):
        pass
    
    def get_dataset(self, dataset_id):
        pass
    
    
    
    def get_datasets(self, database):
        client = MongoClient()
        db = client.get_database(database)
        #datasets = odm.Dataset.objects()
        #print(datasets)
        #print(datasets.select_related())
        coll_tag = db.get_collection('tag')
        coll_tagvar = db.get_collection('tagvar')
        coll_dataset = db.get_collection('dataset')
        dados_dataset = coll_dataset.find()
        datasets = []
        for d in dados_dataset:
            list_tag_ids = []
            for t in d["tag_list"]:
                list_tag_ids.append(t)
            string_tags = "";
            query_tags = {"_id": {"$in":list_tag_ids}}
            dados_tags = coll_tag.find(query_tags)
            i = 0
            j = 0
            for t in dados_tags:
                string_tags = string_tags + " " + t["name"]+"\n"
                i = i+1
                dados_tagvar = coll_tagvar.find({"tag":{"$eq":t["_id"]}})
                #print([d for d in dados_tagvar]) 
                for var in dados_tagvar:
                    j = j + 1
                #print(t)
                #print(string_tags)
            d.update({"tag_names":string_tags})
            d.update({"tags":i})
            d.update({"vars":j})
            #print(d)
            #print(string_tags)
            #print(list_tag_ids)
            datasets.append(d)
        return pd.DataFrame(datasets)
    
    def get_dataset_by_id(self, dataset_id):
        client = MongoClient()
        db = client.get_database()
        coll_tag = db.get_collection('tag')
        coll_dataset = db.get_collection('dataset')
        dataset = coll_dataset.find_one({"_id":{"$eq":dataset_id}})
        return dataset
    