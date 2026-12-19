

#from constantes import *

# import basic math and data analysis
import numpy as np
import scipy as sp
import pandas as pd

# unit managers
import pint
import pint_pandas

#graficos
from matplotlib import pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import pyvis.network as pynt
import networkx as nx

# conexão db
from pymongo import MongoClient
import mongoengine as me
from mongoengine.queryset.visitor import Q
# importing ObjectId from bson library
from bson.objectid import ObjectId

# propriedades
from iapws import IAPWS97 as agua

# utils
import datetime
from pprint import pprint

# pysica 
#import main
from pysica.constantes import *
import pysica.odm as odm

import os


def CondenserPlots(object):
    def __init__(self, **kwargs):
        valid_args = ['name', 'origin_list', 'tag_list_names', 'pre_load', 'tag_list', 'origin_list_names']
        for v in kwargs.values():
            if v not in valid_args: raise Exception
        pre_load = kwargs.get('pre_load')
        self.tag_list_names = list(kwargs.get('tag_list_names'))
        self.origin_list_names = kwargs.get('origin_list_names')
        if pre_load:
            self.preload_data()
            
        self.dataset_name = "Classe pre-definida com tags do SICA" if not kwargs.get('name') else kwargs.get('name')
        origin_list_names = ['SICA'] if not kwargs.get('origin_list_names') else kwargs.get('origin_list_names')

        for o in origin_list_names:
            o
        self.origin_list = odm.DataOrigin.objects(name__in=origin_list_names)
        self.dataset = odm.Dataset(name=self.dataset_name)



    def preloaded_data(self):
        self.tag_list_names = self.tag_list_names+["TE1940C", "TE1942C", "TE1944C", "TE1946C", "TE1941C", "TE1943C", "TE1945C", "TE1947C", "PI1980A", "PI1981A", "Q2400A", "Q2401A", "PI4695", "PI4696", "TE1412", "TE1413", "TE1414", "CXI6748", "CXI6751", "CXI6762", "P_APNT", "PIR08"]
        
    def load_values(self):
        d = self.dataset
        if self.tag_list_names:
            d.populate_tag_list(self.tag_list_names)
        if len(d.tag_list) <= 0:
            raise Exception("lista vazia!!! nenhum tag encontrado")
        
        d.update_df_tags()
        d.update_var_list(source="tag_list")
        d.update_df_vars()
        #d.df_values = pd.DataFrame([v.to_mongo() for v in odm.Values.objects(tag_var__in=d.df_vars['_id'])])

# teste local
if __name__ == '__main__':
    print('lalala')

