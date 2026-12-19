
#from pysica import *
import logging
import mongoengine as me
import openpyxl

#from pysica.constantes import *
#from pysica.utils import *



LOADER_FILES = {
    'config':'pysica.loaders.config',
    'sincronia':'pysica.loaders.sincronia',
    'sica': 'pysica.loaders.sica.Maker'
    
}
#from pysica.loaders.config import ConfigMaker




class LoaderCreator: 
    def __init__(self, maker_key=None, **kwargs) -> None:
        self._makers = {}
        if maker_key:
            self.register(maker_key)
            self.create_loader(maker_key, **kwargs)

    def register_all(self):
        for k, v in LOADER_FILES.items():
            self.register(k, v)
    def register(self, maker_key, maker=None):
        if not maker:
            module = __import__(LOADER_FILES[maker_key], fromlist=['Maker'])
            #logging.info(Maker)
            logging.debug(module)
            maker = module.Maker
        self._makers[maker_key] = module.Maker
    def create_loader(self, maker_key, **kwargs):
        maker = self._makers.get(maker_key)
        if not maker: raise ValueError("maker não encontrado")
        m = maker()
        return m(**kwargs)
    def get(self, i=0):
        return list(self._makers.values())[i]

# logging.info(__name__)
if __name__ == '__main__':

    ld = LoaderCreator('config').get()
    logging.debug(str(ld))
