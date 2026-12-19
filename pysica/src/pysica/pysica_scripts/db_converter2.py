# -*- coding: utf-8 -*-
# config
# sistemas
# uprate
# curvas características

# TODO: 02xxx - conversosres: mapeamento mais generalizado. import_config:
#mapa = {'autor': 'DSAUTOR', 'data_criacao':'dsalguma_coisa em maiusculo', 'feito_por':'Texto666'}
"""
Created on Sun Mar 20 14:24:17 2022

@author: Renato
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


"""
client = MongoClient()
db = client.get_database(MONGO_DATABASE)
connect(db=MONGO_DATABASE, host='localhost')
vali_loader = ld.ValiLoader()
"""
client = MongoClient()
db = client.get_database(MONGO_DATABASE)
connect(db=MONGO_DATABASE, host='localhost')
#vali_loader = ld.ValiLoader()

def db_init(f):
    def wrapper():
        tempo_inicial = time.time()
        f()
        tempo_final = time.time()
        t = tempo_final - tempo_inicial
        print("\nFunção: {0}\nTempo de execução: {1}".format(f.__name__, t))
    return wrapper

def tagficator(tagname):
    string = re.sub(r'[\]\[]', "", tagname.strip())
    string = re.sub(r'[\-\./ ]', "_", string)
    return string.upper()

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

@db_init
def import_sistemas():
    # Lê a lista de sistemas
    # gera 1 tag por sistema, sistemas em ingl~es serão adicionados separadamente, com posterior ligação
    data_origin = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
    with pd.ExcelFile(SYSTEMS_FILE) as xls:
        df = pd.read_excel(xls)
        print(df)
        df.columns = ['tag_pt', 'desc_pt', 'tag_en', 'desc_en']
        def save_lines(l):
            tag_pt_existe = odm.Tag.objects(name=l['tag_pt'], description=l['desc_pt'], data_origin=data_origin).first()
            if tag_pt_existe:
                tag_pt = tag_pt_existe
            else:
                tag_pt = odm.Tag(name=l['tag_pt'], description=str(l['desc_pt']), data_origin=data_origin)
                tag_pt.save() 
            
            tag_en_existe = odm.Tag.objects(name=l['tag_en'], description=l['desc_en'], data_origin=data_origin).first()
            if tag_en_existe:
                tag_en = tag_en_existe
            else:
                tag_en = odm.Tag(name=str(l['tag_en']), description=str(l['desc_en']), data_origin=data_origin)
            
            if l['tag_en']:
                tag_en.save()

            if tag_pt.name and tag_en.name:
                con_desc = str(tag_pt.name)+" (pt) belongs to "+str(tag_en.name)+" (en)"
                con_name = "Sistema "+tag_pt.name
                con_labels= ["BELONGS TO", "SYSTEM"] #TODO: padronizar labels
                con = odm.Connection(
                    name=con_name, description=con_desc, labels=con_labels, 
                    val=1.0, tag_list = [tag_pt, tag_en]).save()
            


        df.apply(save_lines, axis=1)
        #print(len(list_df))
        #df = pd.concat(list_df).reset_index()


@db_init
def import_pmp():
    # lê excel
    # gera um tipo de documento por aba
    # gera 1 documento por linha/processo: PMs, PASR, ETO, PSI, SMP, SMT, PMD, SIT, PEAT, 
    # conecta o processo com o sistema relacionado

    # gera 1 tag por linha: SPR, LV, 

    data_origin = odm.DataOrigin.objects(name="CONFIG_A1").first()
    origin_sistemas = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
    # dados para documentos
    with pd.ExcelFile(CONFIG_FILE) as xls:
        i_pmp = 0
        df = pd.read_excel(xls, i_pmp) 
        def preenche_pms(l):
            col_seq = 'SEQNUM'
            name = str(l['PROCESSO'])+"-"+str(l[col_seq])
            original_name = str(l[col_seq])
            col_descr = 'TITULO'
            description = str(l[col_descr ])
            data = l.to_dict() #TODO: mover pro final 
            col_sector = 'Texto101'
            sector = None
            if l[col_sector]:
                sector = odm.Sector.objects(name=str(l[col_sector])).first()
                if not sector: 
                    sector = odm.Sector(name=str(l[col_sector])).save()
            col_user = 'NOME'
            user = None
            if l[user]:
                username = str(l[col_user]) 
                user = odm.User.objects(name=username, sector=sector, data_origin=data_origin).first()
                if not user:
                    user = odm.User(name=username, sector=sector, data_origin=data_origin).save() 
            
            try:
                date_int = int(l['MUDFASE'])
                modification_date = datetime.timedelta(date_int) + datetime.datetime.utcfromtimestamp(0)
            except:
                date_int = 0
                modification_date = None

            col_sistema = 'DSISTEMA'    
            sistema = odm.Tag.objects(name=str(l[col_sistema]), data_origin=origin_sistemas).first()
            if not sistema: 
                sistema = odm.Tag(name=str(l[col_sistema]), data_origin=data_origin).save()
            
            doc = odm.Documento(
                name=name, description = description, data=data, data_origin=data_origin,
                modification_date = modification_date, user = user, sector = sector,
                original_name=str(l[col_seq])).save()
            print(name+" salvo" if doc else "não salvou: "+name)
            if doc:
                desc = "Doc: "+str(doc.name)+", Sistema: "+str(sistema.name)
                desc= "Doc: {}; Sistema: {}; Autor: {}".format(doc.name, sistema.name, user.name)
                con = odm.Connection(
                    name="SYSTEM PMP AUTHOR", description=desc, labels=["SYSTEM", "DOCUMENT", "AUTHOR"], 
                    val=1.0, tag_list = [sistema], document_list=[doc], user_list=[user], sector_list=[sector]).save()

        df.apply(preenche_pms, axis=1)


@db_init
def import_smp():
    # lê excel
    # gera um tipo de documento por aba
    # gera 1 documento por linha/processo: PMs, PASR, ETO, PSI, SMP, SMT, PMD, SIT, PEAT, 
    # conecta o processo com o sistema relacionado

    # gera 1 tag por linha: SPR, LV, 

    data_origin = odm.DataOrigin.objects(name="CONFIG_A1").first()
    origin_sistemas = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
    # dados para documentos
    with pd.ExcelFile(CONFIG_FILE) as xls:
        i = 1 #SMP
        df = pd.read_excel(xls, i) 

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
        #df['APARTEC_dt'] = pd.to_datetime(df['APARTEC'], errors='coerce')
        df['APARTEC_dt'] = df['APARTEC'].apply(int_dt)
        df['DTENCERRAM_dt'] = df['DTENCERRAM'].apply(str_dt)

        print(df)
        def preenche_smp(l):
            col_seq = 'SEQSMP'
            name = "SMP-"+str(l[col_seq])
            original_name = str(l[col_seq])
            col_descr = 'DESCRICAO'
            description = str(l[col_descr])
            col_sector = 'DORGAO'
            sector = None
            if l[col_sector]:
                sector = odm.Sector.objects(name=str(l[col_sector]), data_origin=data_origin).first()
                if not sector: 
                    sector = odm.Sector(name=str(l[col_sector]), data_origin=data_origin).save()          
            col_autor = 'AUTOR'
            autor = None
            if l[col_autor]:
                username = str(l[col_autor]) 
                autor = odm.User.objects(name=username, sector=sector, data_origin=data_origin).first()
                if not autor:
                    autor = odm.User(name=autor, sector=sector, data_origin=data_origin).save() 
                
            col_sistema = 'DSISTEMA'
            sistema = odm.Tag.objects(name=str(l[col_sistema]), data_origin=origin_sistemas).first()
            if not sistema: 
                sistema = odm.Tag(name=str(l[col_sistema]), data_origin=data_origin).save()
            
            col_engsist = 'ENGSIST'
            engsist = None
            if l[col_engsist]:
                username = str(l[col_engsist]) 
                engsist = odm.User.objects(name=username, sector=sector, data_origin=data_origin).first()
                if not engsist:
                    engsist = odm.User(name=engsist, sector=sector, data_origin=data_origin).save()
            #todos dados:
            data = l.to_dict()
            data.update({col_engsist+"_id": engsist.user_id, col_autor+"_id": autor.user_id})
            md = l['DTENCERRAM_dt']
            doc = odm.Documento(
                name=name, description = description, data=data, data_origin=data_origin,
                modification_date = md, user = autor, sector = sector,
                original_name=original_name)
            doc.save()
            print(name+" salvo" if doc else "não salvou: "+name)

            if doc:
                # TODO: facilitar para um simples left join
                con1 = odm.Connection(
                    name="Sistema SMP", description="Sistema "+sistema.name+" "+doc.name, labels=["DOCUMENTO", "SMP"], 
                    val=1.0, tag_list = [sistema], document_list=[doc], user_list=[autor, engsist], sector_list=[sector]).save()
                con2 = odm.Connection(
                    name="AUTHOR SMP", description="Autor: "+str(doc.name), labels=["DOCUMENT", "AUTHOR"], 
                    val=1.0, tag_list = [sistema], document_list=[doc], user_list=[autor], sector_list=[sector]).save()
                
        df.apply(preenche_smp, axis=1)


@db_init
def import_smp():
    # lê excel
    # gera um tipo de documento por aba
    # gera 1 documento por linha/processo: PMs, PASR, ETO, PSI, SMP, SMT, PMD, SIT, PEAT, 
    # conecta o processo com o sistema relacionado

    # gera 1 tag por linha: SPR, LV, 

    data_origin = odm.DataOrigin.objects(name="CONFIG_A1").first()
    origin_sistemas = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
    # dados para documentos
    with pd.ExcelFile(CONFIG_FILE) as xls:
        i = 1 #SMP
        df = pd.read_excel(xls, i) 

        
        #df['APARTEC_dt'] = pd.to_datetime(df['APARTEC'], errors='coerce')
        df['APARTEC_dt'] = df['APARTEC'].apply(int_dt)
        df['DTENCERRAM_dt'] = df['DTENCERRAM'].apply(str_dt)

        print(df)
        def preenche_smp(l):
            col_seq = 'SEQSMP'
            name = "SMP-"+str(l[col_seq])
            original_name = str(l[col_seq])
            col_descr = 'DESCRICAO'
            description = str(l[col_descr])
            col_sector = 'DORGAO'
            sector = None
            if l[col_sector]:
                sector = odm.Sector.objects(name=str(l[col_sector]), data_origin=data_origin).first()
                if not sector: 
                    sector = odm.Sector(name=str(l[col_sector]), data_origin=data_origin).save()          
            col_autor = 'AUTOR'
            autor = None
            if l[col_autor]:
                username = str(l[col_autor]) 
                autor = odm.User.objects(name=username, sector=sector, data_origin=data_origin).first()
                if not autor:
                    autor = odm.User(name=autor, sector=sector, data_origin=data_origin).save() 
                
            col_sistema = 'DSISTEMA'
            sistema = odm.Tag.objects(name=str(l[col_sistema]), data_origin=origin_sistemas).first()
            if not sistema: 
                sistema = odm.Tag(name=str(l[col_sistema]), data_origin=data_origin).save()
            
            col_engsist = 'ENGSIST'
            engsist = None
            if l[col_engsist]:
                username = str(l[col_engsist]) 
                engsist = odm.User.objects(name=username, sector=sector, data_origin=data_origin).first()
                if not engsist:
                    engsist = odm.User(name=engsist, sector=sector, data_origin=data_origin).save()
            #todos dados:
            data = l.to_dict()
            data.update({col_engsist+"_id": engsist.user_id, col_autor+"_id": autor.user_id})
            md = l['DTENCERRAM_dt']
            doc = odm.Documento(
                name=name, description = description, data=data, data_origin=data_origin,
                modification_date = md, user = autor, sector = sector,
                original_name=original_name)
            doc.save()
            print(name+" salvo" if doc else "não salvou: "+name)

            if doc:
                # TODO: facilitar para um simples left join
                con1 = odm.Connection(
                    name="SYSTEM SMP", description="Sistema "+sistema.name+" "+doc.name, labels=["DOCUMENTO", "SMP"], 
                    val=1.0, tag_list = [sistema], document_list=[doc], user_list=[autor, engsist], sector_list=[sector]).save()
                con2 = odm.Connection(
                    name="AUTHOR SMP", description="Autor: "+str(doc.name), labels=["DOCUMENT", "AUTHOR"], 
                    val=1.0, tag_list = [sistema], document_list=[doc], user_list=[autor], sector_list=[sector]).save()
                con3 = odm.Connection(
                    name="Origem SMP", labels=["DOCUMENT", "DATA ORIGIN", "SMP"]
                )
        df.apply(preenche_smp, axis=1)


@db_init
def import_smt():
    mapa = {'user1': 'DNOME', 'date1':'EMISSAO', 'description':'DESCRICAO', 'obs':'OBS', 'sector1':'DORGAO', }
    mapa = {
        'name': 'SEQNUM',
        'sector': 'DORGAO',
        'user':{'emissor':'DNOME', 'responsavel': 'Texto116'}, 
        'date':{'emissao':'EMISSAO', 'implementacao':'DTIMPLEMENT', 'vencimento':'DTVENCSMT', 'encerramento': 'DTENCERRAM', 'remocao':'DTREMOCAO'},
        'documento': {'lt_impl': 'LTIMPL', 'lt_remoc':'LT_REMOC'},
        'sistema': 'DSISTEMA',
        'description': 'DESCRICAO'}
    #mapa = {'col_seq': 'SEQNUM', 'date1':'EMISSAO', 'description':'DESCRICAO', 'obs':'OBS', 'sector1':'DORGAO', }

    data_origin = odm.DataOrigin.objects(name="CONFIG_A1").first()
    origin_sistemas = odm.DataOrigin.objects(name="SISTEMAS_A1").first()
    
    def preenche_smt(l):
        name_map = None
        # TODO: esse mapeamento está uma merda. vamos continuar com o modo manual
        #setattr(l, mapa['name'])
        name = "SMT-"+str(l[mapa['name']])
        original_name = str(l[mapa['name']])
        description = str(l[mapa['description']])
        #users = []
        col_sector = mapa['sector']
        sector = None
        if l[col_sector]:
            sector = odm.Sector.objects(name=str(l[col_sector]), data_origin=data_origin).first()
            if not sector: 
                sector = odm.Sector(name=str(l[col_sector]), data_origin=data_origin).save() 

        col_sistema = mapa['sistema']
        sistema = odm.Tag.objects(name=str(l[col_sistema]), data_origin=origin_sistemas).first()
        if not sistema: 
            sistema = odm.Tag(name=str(l[col_sistema]), data_origin=data_origin).save()
        users = {}
        for k in mapa['user']:
            col = mapa['user'][k]
            if l[col]:
                username = str(l[col]) 
                user = odm.User.objects(name=username, sector=sector, data_origin=data_origin).first()
                if not user:
                    user = odm.User(name=username, sector=sector, data_origin=data_origin).save()
            users.update({k:user})
        #todos dados:
        data = l.to_dict()
        data.update({k+"_id": users[k].user_id for k in users})
        data.update(users)
        dates = {}
        for k in mapa['date']:
            v = mapa['date'][k]
            try:

                date = datetime.datetime(1900,1,1) + datetime.timedelta(int(l[v]))
            except:
                date = datetime.datetime(1900,1,1)
            dates.update({k:date})
        data.update(dates)
        doc = odm.Documento(
                name=name, description = description, data=data, data_origin=data_origin,
                dates=dates, users = users, sector = sector,
                original_name=original_name)
        doc.save()
        print(name+" salvo" if doc else "não salvou: "+name)
        if doc:
            con1 = odm.Connection(
                    name="SYSTEM SMT", description="Sistema "+sistema.name+" "+doc.name, labels=["DOCUMENTO", "SMT", "SYSTEM"], 
                    val=1.0, tag_list = [sistema], document_list=[doc], user_list=[users[k] for k in users], sector_list=[sector]).save()
    with pd.ExcelFile(CONFIG_FILE) as xls:
        i = 2 #SMT
        df = pd.read_excel(xls, i) 
        df.apply(preenche_smt, axis=1)


def import_lspr():
    
    pass

def import_pasr():
    pass




#import_sistemas()
#import_pmp()
#import_smp()
#import_smt()
