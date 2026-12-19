
import logging
import datetime
import mongoengine as me
import pysica.odm as odm
import pandas as pd
import os
from mongoengine.queryset.visitor import Q

from pysica.utils import tagficator, camel_to_snake
import importlib

class BaseLoader(object):
    def __init__(self, **kwargs) -> None:
        self.origin_name = None
        self.sistemas_name = None
        self.file_type = None
        self.dict_dfs = {}
        self.file_path = None
        self.dir_path = None
        self.map_file_path = None
        self.data_origin_sistema = None
        self.sheets = None
        if kwargs != {}:
            for attr in kwargs:
                setattr(self, attr, kwargs[attr])
        
        self.set_origins()

    def refresh_db(self):
        me.disconnect()
        me.connect(db=self.database)

    def set_origins(self, origin_name=None):
        self.data_origin = odm.DataOrigin.objects(name=self.origin_name).first()
        self.data_origin_sistema = odm.DataOrigin.objects(name=self.sistemas_name).first()

    # leitor básico
    def read_file(self, **kwargs):
        logging.debug('Base Loader')
        logging.debug(__name__)
        logging.debug(f"File Type: {self.file_type}")
        if self.file_type == 'excel':
            self.excel_reader()
        if self.file_type == 'csv':
            self.csv_reader()
        if self.file_type == 'fixed':
            self.fixed_reader()
    
    # 
    def csv_reader(self):
        return pd.read_csv(self.file_path)
        

    def excel_reader(self):
        logging.debug('Arquivo excel')
        logging.debug(__name__)
        with pd.ExcelFile(self.file_path) as xls: 
            if not self.sheets:
                self.sheets = xls.sheet_names
            if self.sheets:
                for sh in self.sheets:
                    df = pd.read_excel(xls, sh) 
                    logging.debug(sh)
                    self.dict_dfs.update({(self.file_path, sh,):df})
        return self.dict_dfs

    def read_batch(self):
        for root, dirs, files in os.walk(self.dir_path):
            for file in files:
                if self.validate_extentions(file):
                     full_path = os.path.join(root, file)
                     logging.debug(full_path)
                     self.read_file(full_path)
    
    def validate_extentions(self, file):
        valid = False
        valid_extentions = {'excel':['.xls', '.xlsx'], 'plain_text':['.txt', '.csv']}
        exts = valid_extentions.get(self.file_type)
        for e in exts: 
            if file.endswith(e): 
                valid = True
                break
        return valid 
    
    def get_map(self, **kwargs):
        
        mappers = odm.Mapper.objects()
        pass

    # abstract
    def create_map(self):
        pass

    def apply_map(self):
        pass

    def save(self):
        pass

    def read_line(self, l):
        pass

    def get_element(self, element, mapper, linha, isclass = True):
        df_map = pd.DataFrame(mapper.map)
        table_suffix = tagficator(mapper.table)
        list_els = []
        if not isclass:
            df = df_map[df_map['elementos'].str.contains(element, na=False)]
            df['campo'].apply(lambda l: list_els.append(tagficator(str(linha[l]))))
            el = "_".join(list_els)
            el = table_suffix+'__'+el if table_suffix and element in ['name', 'text'] else el
            return el
        if element == 'name':
            df = df_map[df_map['elementos'].str.contains(element, na=False)]
            df['campo'].apply(lambda l: list_els.append(tagficator(str(linha[l]))))
            return list_els
        if element == 'text':
            df = df_map[df_map['contextos'].str.contains('texto', na=False)]
            df['campo'].apply(lambda l: list_els.append(str(linha[l])))
            texto = "\n----".join(list_els)
            return list_els


        obj = getattr(importlib.import_module('pysica.odm'), element)
        df = df_map[df_map['elementos'].str.contains(element, na=False)]
        list_els = []
        list_elports = []
        def get_els(l):
            info = str(linha[l['campo']])
            list_contextos_names = l['contextos'].split(',')
            list_contextos_names = [aa.strip() for aa in list_contextos_names]
            contextos = []
            objects = obj.objects((Q(name__contains=tagficator(info)) | Q(original_name=info) )&Q(data_origin=self.data_origin))
            if objects and len(objects) > 0:
                logging.debug(f"Total OBJECTS {element} found: {len(objects)}")
                instance = objects[0]
            else:
                instance = obj(name = tagficator(info), original_name = info, data_origin = self.data_origin)
            for cn in list_contextos_names:
                ctx = odm.Context.objects(name=cn).first()
                if not ctx: ctx = odm.Context(name=cn)
                contextos.append(ctx)
            list_elports.append(odm.ConnectionPort(**{camel_to_snake(element):instance}, context_list=contextos))
            list_els.append(instance)

        df.apply(get_els, axis=1)
        return list_els, list_elports
    # tratando as datas:

    def event_date_line(l, tipo='str'):
        if type(l) == 'int' or tipo == 'int':
            try:
                i = int(l)
                date = datetime.datetime(1900,1,1) + datetime.timedelta(i)
                return date
            except Exception as e:
                logging.warning(str((tipo, e, l,)))
                return datetime.datetime(1900,1,1)
        elif tipo == 'str':
            try:
                date = datetime.datetime.strptime(l, "%d/%m/%Y") 
                return date
            except Exception as e:
                logging.warning(str((tipo, e, l,)))
                return datetime.datetime(1900,1,1)
        else:
            try:
                date = datetime.datetime.strptime(l, tipo) 
                return date
            except Exception as e:
                logging.warning(str((tipo, e, l,)))
                return datetime.datetime(1900,1,1)