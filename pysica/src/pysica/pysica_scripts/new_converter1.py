#from pysica_configA1 import Loader as ld
#from data_sources import configA1
#from .. import data_sources
#from ..data_sources import configA1 
import sys
print(sys.path)
#import pysica
import pysica.loaders.configA1 as x

loader = x.Loader()
loader().read_file()