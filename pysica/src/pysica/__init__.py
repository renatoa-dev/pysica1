# init do pysica lalala
#from constantes import *


#MAIN_TITLE = "PySICA v0.0.0"

#from constantes import *
#TODO: 01xxx - 

from pysica.constantes import *
#from constantes import *

# import basic math
import numpy as np
import scipy as sp
import pandas as pd

# unit manager
import pint


import pint_pandas

#graficos
from matplotlib import pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go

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
import pysica.odm as odm
#import odm_classes as ocl

# grafos
from pyvis.network import Network
import networkx as nx

import os



me.connect(db=MONGO_DATABASE, host='localhost')


import pint
import pint_pandas
ur = pint.UnitRegistry()
ur.load_definitions(PINT_FILE)
Qdd = ur.Quantity
pint_pandas.PintType.ureg = ur