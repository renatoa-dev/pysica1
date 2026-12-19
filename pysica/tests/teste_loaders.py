
# TODO: 03xxx - tomar vergonha na cara e escrever os testes antes de iniciar a próxima fase
#from pysica.data_sources.configA1 import Loader as config_loader
#import pysica.loaders.configA1 as ld_config
#import pysica.loaders.sica as ld_sica
#import pysica.loaders.sincronia as ld_sincronia

#from pysica.data_generators import popular_db

from pysica.loaders.loader import LoaderCreator
from pysica.utils import DatabaseManager
from pysica.constantes import MONGO_DATABASE

dbm = DatabaseManager(MONGO_DATABASE)
dbm.reset_database()
dbm.popular_origens()

creator = LoaderCreator('config')
loader = creator.create_loader('config', type='excel')
print(loader)
loader.import_data()

exit(0)
import pandas as pd
with pd.ExcelFile('output.xlsx') as xls:
    df = pd.read_excel(xls, 'sem index 4')
    sr = df['value'].drop_duplicates()
with pd.ExcelWriter('output2.xlsx') as xls:
    sr.to_excel(xls)
    #df2 = pd.DataFrame(sr)
