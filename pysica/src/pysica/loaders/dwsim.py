from base_loader import BaseLoader

class DwsimLoader(BaseLoader):
    def __init__(self, **kwargs):
        #super(DwsimLoader, self).__init__()
        pass
    
    def event_date_line(l, tipo='str'):
        return super().event_date_line(tipo)