# -*- coding: utf-8 -*-

# SICA
# Ovation
# Osciloscópio
# Simulador TODO: fix date
# Ovation do simulador TODO: fix date


"""
Created on Sun Oct 16 23:30:29 2022

@author: nato
"""
import loaders as ld
from constantes import *
from pymongo import MongoClient
import odm
from mongoengine import connect
import pandas as pd
import os
from pprint import pprint
import sys
import datetime
import re
import time
import numpy as np
from utils import *


"""
client = MongoClient()
db = client.get_database(MONGO_DATABASE)

vali_loader = ld.ValiLoader()
"""






@db_init        
def import_sica_tags():
    print("\n\n*** Importando tags SICA_TXT ...")
    #coll_mea_unit = db.get_collection('mea_unit')
    # definindo origem
    origin_name = 'SICA_TXT'
    origin = odm.DataOrigin.objects(name__contains=origin_name).first()
    documento = odm.Documento.objects(name = origin.name+": Base", data_origin = origin).first()
    documento.original_name=SICA_TAGFILE
    documento.save()
    df_raw = pd.read_fwf(SICA_TAGFILE, encoding = 'ISO-8859-1')
    list_tags_sica = df_raw.to_dict('records')
    for ref in list_tags_sica:
        ue_str = ref['Unidade_Engenharia']
        ue = odm.MeaUnit.objects(name=ue_str, data_origin = origin).modify(upsert=True, set__name=ue_str, set__data_origin=origin)
        #k={'name':ue_str}
        #coll_mea_unit.update(k, kwargs)
        tag = odm.Tag(name=tagficator(ref["Referencia"]), original_name=ref["Referencia"], description=ref['Descricao'], alt_names=[ref['Codigo_Instrumento']], data=ref, mea_unit = ue, data_origin=origin, documento=documento) 
        ass = tag.save()
        #print(ass, tag.name, tag.description)

@db_init
def create_sica_vars():
    print("\n\n*** Criando varíaveis SICA_TXT ...")
    origin_name = 'SICA_TXT'
    data_origin = odm.DataOrigin.objects(name__contains=origin_name).first()
    documento = odm.Documento.objects(name__contains= data_origin.name+": Base").first()
    # create master vars
    df_tagvar = pd.DataFrame(TAGVAR_SICA_TXT)
    vars_list = df_tagvar.to_dict('records')
    #mea_unit = odm.MeaUnit.objects(name=, values)
    for var in vars_list:
        tagvar = odm.TagVar(name=tagficator(var['name']), original_name = var['name'], unit=var['mea_unit'], description="Variável pai para nomear variável SICA: "+var['name'], data_origin = data_origin, documento = documento)
        tagvar.save()
    
    # get tags
    tags = odm.Tag.objects(data_origin=data_origin, documento=documento)
    master_tagvar_vali = odm.TagVar.objects(data_origin = data_origin, documento=documento)
    for tag in tags:
        for master_var in master_tagvar_vali:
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
            tagvar = odm.TagVar(name=master_var['name'], original_name=master_var['original_name'], description = description, tag = tag, alias=[tag['name']], unit=unit_name, mea_unit = ue, data_origin=data_origin, categorical = is_categorical, parent_var=master_var)
            tagvar.save()

@db_init
def import_ovation():
    
    origin_name = 'OVATION'
    print("\n\n*** Importando de "+origin_name+"...")
    origin = odm.DataOrigin.objects(name__contains=origin_name).first()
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
                tag = odm.Tag(name=tagname, original_name=chave, data_origin=origin )
                tag.save()
                tagvar = odm.TagVar(tag=tag, name='val', original_name=chave, unit=None, mea_unit=None)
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
                
                
    

@db_init
def import_simulador():
    origin_name = 'SIMULADOR_A1'
    print("\n\n*** Importando de "+origin_name+"...")
    origin = odm.DataOrigin.objects(name__contains=origin_name).first()
    caminhos = [SIMULADOR_DIR]
        
    for caminho in caminhos:
        print(caminho)
        arquivos = os.listdir(caminho)
        for arquivo in arquivos:
            print(arquivo)
            if arquivo[0] == "!": continue
            df_raw = pd.read_csv(caminho+arquivo, sep='\t')
            dict_dados = df_raw.to_dict()
            chaves = list(dict_dados.keys())
            #print(chaves)
            #sys.exit(0)
            #chaves = df_raw.columns
            df_raw['date'] = pd.to_datetime(df_raw.iloc[:,0].str.strip(), format="%H:%M:%S")
            
            #print(df_raw['date'])
            tagname = chaves[3]
            tag = odm.Tag(name=tagname, original_name=tagname, data_origin=origin )
            tag.save()
            tagvar = odm.TagVar(tag=tag, name='val', original_name=tagname, unit=None, mea_unit=None)
            tagvar.save()
            list_values = []
            df_raw.apply(lambda row: list_values.append(odm.Values(val=row[tagname], date=row['date'], tag_var=tagvar)), axis=1)
            a = odm.Values.objects.insert(list_values)

@db_init
def import_simulador_ovation():
    origin_name = 'SIMULADOR_OVATION'
    print("\n\n*** Importando de "+origin_name+"...")
    origin = odm.DataOrigin.objects(name__contains=origin_name).first()
    caminhos = [SIMULADOR_OVATION_DIR]
    for caminho in caminhos:
        arquivos = os.listdir(caminho)
        for arquivo in arquivos:
            print(arquivo)
            #TODO: encode pro arquivo ovation. Abrir com Pandas sem precisar de tratamento externo
            df_raw = pd.read_csv(caminho+arquivo, sep='\t', encoding='UTF-8')
            df_raw['date'] = pd.to_datetime(df_raw.iloc[:,0].str.strip(), format="%m/%d/%Y %H:%M:%S %p")
            print([coluna for coluna in df_raw.columns])
            #print(df_raw['Date/Time'])
            df_raw = df_raw.drop(df_raw.columns[0], axis=1)
            chaves = df_raw.columns
            excluidos = ['Date/Time', 'date']
            for chave in chaves:
                if chave in excluidos: continue
                tagname = tagficator(chave.split('@')[0])
                tag = odm.Tag(name=tagname, original_name=chave, data_origin=origin )
                tag.save()
                tagvar = odm.TagVar(tag=tag, name='val', original_name=chave, unit=None, mea_unit=None)
                tagvar.save()
                
                list_values = []
                
                def insert_row(row):
                    print(pd.to_datetime(row['date']))
                    list_values.append(odm.Values(val=row[chave], date=row['date'], tag_var=tagvar))
                df_raw.apply(insert_row, axis=1)
                a = odm.Values.objects.insert(list_values)
                
                #df_raw.apply(lambda row: list_values.append(odm.Values(val=row[chave], date=row['date'])))
                
@db_init
def import_sica_values():
    origin_name = 'SICA_TXT'
    print(origin_name)
    print("\n\n*** Importando valores de "+origin_name+"...")
    origin = odm.DataOrigin.objects(name__contains=origin_name).first()
    #df_raw = pd.read_fwf(SICA_TAGFILE, encoding = 'ISO-8859-1')
    #pastas = ['!dados2021\\', '!stretch_out_2022\\', '!Parada e partida 2021\\', '!uprate_lote1\\', 'partida 2022\\', 'Dados SICA 2020-11-14 10s\\']
    #pastas = ['outros_dados\\', '!Parada 2021\\']
    pastas = ['!stretch_out_2022\\', 'outros_dados\\']
    #pastas = ['!partida 2022\\', '!stretch_out_2022\\']
    caminhos = [SICA_IMPORT_DIR+pasta for pasta in pastas]
    
        
    for caminho in caminhos:
        print(caminho)
        arquivos = os.listdir(caminho)
        for arquivo in arquivos:
            print(arquivo)
            # name, description, mea_unit, date, value, status 
            colspec = [(0,7), (8, 59), (59,70),(70,90), (91,116), (116,-1)]
            df_raw = pd.read_fwf(caminho+arquivo, encoding = 'ISO-8859-1', colspecs=colspec)
            colunas_raw = df_raw.columns
            colunas_novas = ['name', 'description', 'mea_unit', 'date', 'val', 'status']
            #print(colunas_raw)
            #print(colunas_novas)
            dict_colunas = {}
            for velha, nova in zip(colunas_raw, colunas_novas):
                dict_colunas.update({velha:nova})
            df = df_raw.rename(dict_colunas, axis=1)
            #print(df.columns)
            #print(dict_colunas)
            #print(df[['date', 'status']].head(5))
            #print(df[['description', 'mea_unit']].head(5))
            df['date'] = pd.to_datetime(df['date'])
            names = df['name'].unique()

            #df2 = pd.pivot_table(df, columns=['name', 'val', 'status'], index='date')
            #df2 = pd.pivot_table(df, columns='name', index='date', values=['val', 'status'])
            #df2 = df2.reset_index().resample("{}S".format(resample_time), on='date').agg(np.mean)
            
            for name in names:
                print(name)
                tag = odm.Tag.objects(name = name, data_origin = origin).first()
                valor = odm.TagVar.objects(tag = tag, name='VALOR').first()
                status = odm.TagVar.objects(tag = tag, name='STATUS').first()
                
                filtro = df['name'] == name
                
                df2 = pd.pivot_table(df[filtro], index='date', values=['val', 'status']).reset_index()
                df2 = df2.resample("{}S".format(RESAMPLE_TIME), on='date', convention='end').agg(['mean', 'min', 'max', 'first', 'last', 'count'])
                df2 = df2.reset_index()
                #df3 = df2.unstack()

                #print(df2.columns)
                #print(df2.index)

                list_values = []
                
                #df[filtro].apply(lambda row: list_values.append(odm.Values(val=row['val'], date=row['date'], tag_var=valor)), axis=1)
                def insert_val(row):
                    data = pd.to_datetime(row.date)[0]
                    #print("Data impressa:", data)
                    val_data = odm.Values(date=data, tag_var=valor, val=row['val']['mean'], 
                        openv=row['val']['first'], closev=row['val']['last'], size=row['val']['count'], 
                        maxv=row['val']['max'], minv=row['val']['min'])
                    #print(val_data.val, val_data.date)
                    list_values.append(val_data)

                def insert_status(row):
                    data = pd.to_datetime(row.date)[0]
                    val_data = odm.Values(
                        val=row['status']['mean'], date=data, tag_var=status, 
                        openv=row['status']['first'], closev=row['status']['last'], 
                        size=row['status']['count'], maxv=row['status']['max'], 
                        minv=row['status']['min'])
                    list_values.append(val_data)
                    #print(val_data.val, val_data.date)
                df2.apply(insert_val, axis=1) 
                df2.apply(insert_status, axis=1)
                datas_inseridas = [(val.val, val.date) for val in list_values]
                #print("datas inseridas:  ", datas_inseridas)
                odm.Values.objects.insert(list_values)
                


                
@db_init
def import_osciloscopio():
    # definindo origem
    origin_name = 'OSCILOSCOPIO'
    print(origin_name)
    data_origin = odm.DataOrigin.objects(name__contains=origin_name).first()
    arquivo = OSCILOSCOPIO_DIR+'osciloscopio.csv'
    df = pd.read_csv(arquivo, delimiter=';')
    #print(df)
    dt_timestart = datetime.datetime.strptime("22/07/29 14:17:11", "%y/%m/%d %H:%M:%S")
    #df = df.rename({'Time': 'date'})
    df = df.rename({'CH2(V)': 'PT-4801', 'CH7(V)': 'PT-4803'},axis=1)
    
    #df['date'] = dt_timestart+datetime.timedelta(seconds=df['Time'])
    df['date'] = df['Time'].apply(lambda linha: dt_timestart+datetime.timedelta(seconds=linha))
    list_tagnames = ['PT-4801', 'PT-4803']
    for tagname in list_tagnames:
        print("importando "+tagname)
        tag = odm.Tag(name=tagficator(tagname), original_name=tagname, data_origin=data_origin, description=tagname+" Osciloscópio").save()
        tagvar = odm.TagVar(tag = tag, name='val', unit='V').save()
        list_values = []
        
        #filtro = df[tagname] == tagname 
        df2 = pd.pivot_table(df[['date', tagname]], index='date', values=tagname)
        df2 = df2.reset_index()
        df2 = df2.resample("{}S".format(RESAMPLE_TIME), on='date', convention='end').agg(['mean', 'min', 'max', 'first', 'last', 'count'])
        df2 = df2.reset_index()
        
        def fill_values(row):
            print(row.date)
            data = pd.to_datetime(row.date[0])

            list_values.append(odm.Values(
                tag_var=tagvar, val = row[tagname]['mean'], minv= row[tagname]['min'], 
                maxv= row[tagname]['min'], openv= row[tagname]['first'], closev= row[tagname]['last'], 
                size = row[tagname]['count'], date=data))
        df2.apply(fill_values, axis=1)    
        a = odm.Values.objects.insert(list_values)



#--NEW DATABASE
#drop_database()
#popular_origens()

#--SICA_TXT--
#import_sica_tags()
#create_sica_vars()
#import_sica_values()

#--OVATION--
#import_ovation()

#--SIMULADOR--
#import_simulador()
#import_simulador_ovation()

#--OSCILOSCOPIO--
#import_osciloscopio()



"""
test_origin()
import_vali_mea()

import_vali_dvr()

import_sica_tags()
update_tag_same_as()


import_sica_values()

normalizar_ue()
"""
#print(tagficator("                 - ACTUAL-EFF..IC//-..-   -._[.][..]a                                                                  "))

