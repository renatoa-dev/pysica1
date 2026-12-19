import pyodbc 
import datetime
from mongoengine import connect, disconnect
import pandas as pd
from utils import *
import odm

class Connection(object):
    def __init__(self, **kwargs):
        self.server = 'localhost' 
        self.database = 'SICA1_SQL' 
        self.username = 'sa' 
        self.password = 'Vali1234'
        if (kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)
        self.conn = pyodbc.connect('DRIVER={ODBC Driver 17 for SQL Server};SERVER='+self.server+';DATABASE='+self.database+';UID='+self.username+';PWD='+ self.password)
        self.cursor = self.conn.cursor
    
    def get_cursor(self):
        return self.cursor
    

class Loader(object):
    """
    documentation
    """
    def __init__(self, **kwargs):
        self.vali_connection = Connection(**kwargs) ## TODO: guardar as conexões em um método de classe
        self.cursor = self.vali_connection.cursor()
        #print("iniciou ValiLoader")
        
    def change_database(self, database):
        """
        Parameters
        ----------
        database : TYPE str
            
        muda a conexão ao banco de dados

        Returns
        -------
        None.

        """
        self.vali_connection = Connection(database = database) ## TODO: guardar as conexões em um método de classe
        self.cursor = self.vali_connection.cursor()
    
    def get_vali_mea(self, list_tags, inicio, fim):
        """ Retorna tupla resultados, colunas. Este será o padrão das consultas """
        format_string = '%Y-%m-%d %H:%M:%S'
        dt_inicio = datetime.datetime.strptime(inicio, format_string)
        dt_fim = datetime.datetime.strptime(fim, format_string)
        query = "SELECT TAG_DEF.PSC, MEA.Date_Acquisition, MEA.Value_Average FROM MEA LEFT JOIN TAG_DEF ON MEA.PSC = TAG_DEF.PSC WHERE MEA.PSC IN {0} AND MEA.Date_Acquisition BETWEEN '{1}' AND '{2}'".format(str(tuple(list_tags)), dt_inicio.isoformat(), dt_fim.isoformat())
        #print(query)
        self.cursor.execute(query)
        #dados_mea = self.cursor.fetchall()
        '''
        dados_mea = []
        for linha in self.cursor.fetchall():
            print(linha)
            dados_mea.append(list(linha))
        '''
        # tentar da forma pytônica
        dados_mea = [list(linha) for linha in self.cursor.fetchall()]
        colunas = [c[0] for c in self.cursor.description]
        df_mea = pd.DataFrame(dados_mea, columns = colunas)
        #df_mea.columns = colunas
        return df_mea

    def get_sica1sql_tags(self):
        self.change_database('SICA1_SQL')
        """
        Returns
        -------
        dados_tags : TYPE
            DESCRIPTION.
        colunas : TYPE
            DESCRIPTION.

        """
        query = """
            SELECT [PSC] ,[Description] ,[UE]
      FROM [SICA1_SQL].[dbo].[TAG_DEF]"""
        return self.execute_sql(query)
        
    def get_angra1dvr_tags(self):
        self.change_database('ANGRA1_DVR')
        query = """
            SELECT  Tags.TagID, Tags.Name, Tags.Comment, Tags.Consolidation, PhysUnits.Name as UE, Tags.PhysUnitID
  FROM [ANGRA1_DVR].[dbo].[Tags] left join 
  [ANGRA1_DVR].[dbo].[PhysUnits] on Tags.PhysUnitID = PhysUnits.PhysUnitID where Comment != ''
      """
        return self.execute_sql(query)
    
    def get_runs(self):
        self.change_database('ANGRA1_DVR')
        query = """
            SELECT  *
            FROM [ANGRA1_DVR].[dbo].[Runs]
      """
        dados_runs, col_runs = self.execute_sql(query)
        #print(dados_runs, col_runs)
        query = "SELECT Tags.Name ,Runs.Run, sum (TagValues.Measurement) as Measurement FROM TagValues LEFT JOIN Tags on Tags.TagID = TagValues.TagID LEFT JOIN Runs  on Runs.Run = TagValues.Run where Tags.Comment = '' and Tags.Consolidation is null group by Runs.Run, Tags.Name order by Runs.Run asc, Tags.Name" 
        dados_runvalues, col_runvalues = self.execute_sql(query)
        col_values = []
        run_id_temp = 1
        dados_runs_final = []
        for run in dados_runs:
            run_data = run
            run_id = run[0]
            for rv in dados_runvalues:
                if (run_id_temp == run_id):
                    col_values.append(rv[0])
                if rv[1] > run_id: 
                    break
                elif rv[1] == run_id:
                    #print(run_data)
                    run_data.append(rv[2])
                    #print(run_data)
                
            dados_runs_final.append(run_data)
        col_runs = col_runs + col_values
        print(col_runs)
        return dados_runs_final, col_runs
        
    def get_sica1sql_values(self):
        self.change_database('SICA1_SQL')
        query = """
            SELECT TAG_DEF.PSC, MEA.Date_Acquisition, MEA.Value_Average 
            FROM MEA LEFT JOIN TAG_DEF ON MEA.PSC = TAG_DEF.PSC 
            """
        #print(query)
        return self.execute_sql(query)
    
    def get_angra1dvr_ue(self):
        self.change_database('ANGRA1_DVR')
        query = "SELECT PhysUnitID ,[Name] FROM [PhysUnits]"
        #print(query)
        return self.execute_sql(query)
    
    def get_sica1sql_ue(self):
        self.change_database('SICA1_SQL')
        query = "SELECT distinct [UE] FROM [SICA1_SQL].[dbo].[TAG_DEF]"
        #print(query)
        return self.execute_sql(query)
    
    def execute_sql(self, query):
        self.cursor.execute(query)
        dados = [list(linha) for linha in self.cursor.fetchall()]
        colunas = [c[0] for c in self.cursor.description]
        return dados,colunas
        
    def get_angra1dvr_values(self, tagname=None, taglist = []):
        self.change_database('ANGRA1_DVR')
        query_resto = ""
        if tagname:
            query_resto = " and Tags.name='{0}'".format(tagname)    
        if taglist:
            lista_sql = str(taglist).replace('[', '(').replace(']', ')')
            query_resto = " and Tags.name in {0}".format(lista_sql)
        query = "SELECT  Tags.Name, Runs.Date, TagValues.* FROM TagValues left join Runs on TagValues.Run = Runs.Run left join Tags on TagValues.TagID = Tags.TagID WHERE Tags.Consolidation is not null {}".format(query_resto)
        print(query)
        return self.execute_sql(query)
        
    def get_vali_mea22222(self, list_tags, inicio, fim):
        format_string = '%Y-%m-%d %H:%M:%S'
        dt_inicio = datetime.datetime.strptime(inicio, format_string)
        dt_fim = datetime.datetime.strptime(fim, format_string)
        query = "SELECT TAG_DEF.PSC,TAG_DEF.Description, TAG_DEF.UE, MEA.Date_Acquisition, MEA.Value_Average FROM MEA LEFT JOIN TAG_DEF ON MEA.PSC = TAG_DEF.PSC WHERE MEA.PSC IN {0} AND MEA.Date_Acquisition BETWEEN '{1}' AND '{2}'".format(str(tuple(list_tags)), dt_inicio.isoformat(), dt_fim.isoformat())
        #print(query)
        self.cursor.execute(query)
        dados_mea = self.cursor.fetchall()
        colunas = [c[0] for c in self.cursor.description]
        resultados = []
        for linha in dados_mea:
            resultados.append(dict(zip(colunas, linha)))
        # print(colunas)
        return resultados
    
    def get_vali_dvr(self, list_tags, inicio, fim):
        """ Retorna tupla resultados, colunas. Este será o padrão das consultas """
        format_string = '%Y-%m-%d %H:%M:%S'
        dt_inicio = datetime.datetime.strptime(inicio, format_string)
        dt_fim = datetime.datetime.strptime(fim, format_string)
        query = """SELECT TAG_DEF.PSC, MEA.Date_Acquisition, MEA.Value_Average FROM MEA LEFT JOIN TAG_DEF ON MEA.PSC = TAG_DEF.PSC WHERE MEA.PSC IN {0} AND MEA.Date_Acquisition BETWEEN '{1}' AND '{2}'""".format(str(tuple(list_tags)), dt_inicio.isoformat(), dt_fim.isoformat())
        #print(query)
        self.cursor.execute(query)
        #dados_mea = self.cursor.fetchall()
        '''
        dados_mea = []
        for linha in self.cursor.fetchall():
            print(linha)
            dados_mea.append(list(linha))
        '''
        # tentar da forma pytônica
        dados_mea = [list(linha) for linha in self.cursor.fetchall()]
        colunas = [c[0] for c in self.cursor.description]
        df_mea = pd.DataFrame(dados_mea, columns = colunas)
        #df_mea.columns = colunas
        return df_mea

    def import_definitions(self):
        pass


    @db_init
    def import_dvr_tags(self, database = 'ANGRA1_DVR'):
        print("\n\n*** Importando tags...")

        origin_name = database
        print(origin_name)
        origin = odm.DataOrigin.objects(name__contains=origin_name).first()
        
        #origin = db.get_collection('data_origin').find_one({'name':origin_name})
        #origin_id = origin['_id']
        
        # import physical units
        dados_ue, col_ue = self.get_angra1dvr_ue()
        for dado in dados_ue:
            ue = odm.MeaUnit(name=dado[1], original_id = dado[0], data_origin = origin)
            #um = {'name':dado[1]}
            ue.save()
        
        # import tags
        dados_tag_vali, colunas_tag_vali = self.get_angra1dvr_tags()
        tags = []
        for dado in dados_tag_vali:
            tag = odm.Tag(name=tagficator(dado[1]), description=dado[2], original_name=dado[1])
            tag.data_origin = origin
            ue = odm.MeaUnit.objects(name = dado[4], data_origin = origin).first()
            #print("Tag: {}    Origem: {}        UE Original: {}     UE buscado: {}".format(tag.name, tag.data_origin.name, dado[4], ue.name))
            tag.mea_unit = ue
            tags.append(tag)
        odm.Tag.objects.insert(tags)

    @db_init
    def create_dvr_vars(self, database = 'ANGRA1_DVR'):
        print("\n\n*** Criando varíaveis ...")
        origin_name = database
        print(origin_name)
        data_origin = odm.DataOrigin.objects(name__contains=origin_name).first()
        # create master vars
        df_tagvar = pd.DataFrame(TAGVAR_DVR)
        vars_list = df_tagvar.to_dict('records')
        #mea_unit = odm.MeaUnit.objects(name=, values)
        for var in vars_list:
            tagvar = odm.TagVar(name=tagficator(var['name']), original_name = var['name'], unit=var['mea_unit'], description="Variável pai para nomear variável do Vali: "+var['name'], data_origin = data_origin)
            tagvar.save()
        
        # get tags
        tags = odm.Tag.objects(data_origin=data_origin)
        master_tagvar_vali = odm.TagVar.objects(data_origin = data_origin)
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
                description = '('+master_var['name']+') '+tag['name']+' - '+tag['description']+' - '+master_var['description']
                tagvar = odm.TagVar(name=master_var['name'], original_name=master_var['original_name'], description = description, tag = tag, alias=[tag['name']], unit=unit_name, mea_unit = ue, data_origin=data_origin, categorical = is_categorical)
                tagvar.save()

    @db_init
    def import_dvr_runs(self):
        print("\n\n*** Importando runs...")
        # import runs
        dados_run, colunas_run = self.get_runs()
        runs=[]
        for dado in dados_run:
            run = odm.Run(
                date = dado[colunas_run.index('Date')]
                ,original_id = dado[colunas_run.index('Run')]
            )
            run.values = {}
            for val, coluna in zip(dado, colunas_run):
                col_fmt = tagficator(coluna)
                run.values.update({col_fmt:val})
            #run.save()
            runs.append(run)
        odm.Run.objects.insert(runs)

    @db_init
    def import_sicasql_tags(self, database = 'SICA1_SQL'):
        print("\n\n*** Importando tags SICA1_SQL ...")
        
        # definindo origem
        origin_name = database
        print(origin_name)
        origin = odm.DataOrigin.objects(name__contains=origin_name).first()
        
        # import physical units
        dados_ue, col_ue = self.get_sica1sql_ue()
        for dado in dados_ue:
            ue = odm.MeaUnit(name=dado[0], data_origin = origin)
            ue.save()
        
        # insere tags
        dados_tag_mea, colunas_tag_mea = self.get_sica1sql_tags()
        for dado in dados_tag_mea:
            tag = odm.Tag(name=tagficator(dado[0]), original_name = dado[0], description=dado[1], mea_unit=dado[2])
            tag.data_origin = origin
            ue = odm.MeaUnit.objects(name = dado[2], data_origin = origin).first()
            tag.mea_unit = ue
            tag.save()

    @db_init        
    def create_sicasql_vars(self, database = 'SICA1_SQL'):
        print("\n\n*** Criando varíaveis SICA1_SQL ...")
        origin_name = database
        print(origin_name)
        data_origin = odm.DataOrigin.objects(name__contains=origin_name).first()
        # create master vars
        df_tagvar = pd.DataFrame(TAGVAR_SICA1_SQL)
        vars_list = df_tagvar.to_dict('records')
        #mea_unit = odm.MeaUnit.objects(name=, values)
        for var in vars_list:
            tagvar = odm.TagVar(name=tagficator(var['name']), original_name = var['name'], unit=var['mea_unit'], description="Variável pai para nomear variável do banco SICA1_SQL: "+var['name'], data_origin = data_origin)
            tagvar.save()
        
        # get tags
        tags = odm.Tag.objects(data_origin=data_origin)
        master_tagvar_vali = odm.TagVar.objects(data_origin = data_origin)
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
                description = ''+tag['name']+' - '+tag['description']+' - '+master_var['description']+' ('+unit_name+')'
                tagvar = odm.TagVar(name=master_var['name'], original_name=master_var['original_name'], description = description, tag = tag, alias=[tag['name']], unit=unit_name, mea_unit = ue, data_origin=data_origin, categorical = is_categorical, parent_var=master_var)
                tagvar.save()