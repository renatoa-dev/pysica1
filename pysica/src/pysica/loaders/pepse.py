
def iapws_gen():
    T = Qdd(np.linspace(23, 373, 100), 'degC')
    P1 = Qdd(np.linspace(200, 8000, 50), 'kPa')
    P2 = Qdd(np.linspace(1, 200, 50), 'kPa')
    P3 = Qdd(np.linspace(8000, 21000, 50), 'kPa')
    P = np.concatenate([P1, P2, P3])
    x1 = np.linspace(0, 1, 20)
    x2 = np.linspace(0, 0.1, 10)
    x3 = np.linspace(0.9, 1, 10)
    x = np.concatenate([x1, x2, x3])
    H = Qdd(np.linspace(50, 5000, 100), 'kJ/kg')
    #list_T.to('kelvin').magnitude

    inputs_sat = np.array(np.meshgrid(T.to('kelvin').magnitude, x)).T.reshape(-1, 2)
    inputs_nonsat = np.array(np.meshgrid(T.to('kelvin').magnitude, P.to('MPa').magnitude)).T.reshape(-1, 2)
    inputs_Hcte = np.array(np.meshgrid(H.magnitude, P.to('MPa').magnitude)).T.reshape(-1, 2)

    sat_props = np.array([agua(T = l[0], x=l[1]) for l in inputs_sat])
    nonsat_props = np.array([agua(T = l[0], P=l[1]) for l in inputs_nonsat])
    hcte_props = np.array([agua(h = l[0], P=l[1]) for l in inputs_Hcte])

    dict_sat = {'h': np.array([prop.h for prop in sat_props]),
                 's': np.array([prop.s for prop in sat_props]),
                 'x': np.array([prop.x for prop in sat_props]),
                 'P': np.array([prop.P for prop in sat_props]),
                  'T': np.array([prop.T for prop in sat_props]),
                'v': np.array([prop.v for prop in sat_props]),
                'u': np.array([prop.u for prop in sat_props]),
                'g': np.array([prop.g for prop in sat_props]),
                'Z_liq': np.array([np.float64(prop.Liquid.Z) for prop in sat_props]),
                'Z_vap': np.array([np.float64(prop.Vapor.Z) for prop in sat_props]),
                'cp_liq': np.array([np.float64(prop.Liquid.cp) for prop in sat_props]),
                'cp_vap': np.array([np.float64(prop.Vapor.cp) for prop in sat_props]),
                'cv_liq': np.array([np.float64(prop.Liquid.cv) for prop in sat_props]),
                'cv_vap': np.array([np.float64(prop.Vapor.cv) for prop in sat_props]),
                 }
    df_sat = pd.DataFrame(dict_sat)
    dict_nonsat = {'h': np.array([prop.h for prop in nonsat_props]),
                 's': np.array([prop.s for prop in nonsat_props]),
                 'x': np.array([prop.x for prop in nonsat_props]),
                 'P': np.array([prop.P for prop in nonsat_props]),
                  'T': np.array([prop.T for prop in nonsat_props]),
                   'v': np.array([prop.v for prop in nonsat_props]),
                   'u': np.array([prop.u for prop in nonsat_props]),
                   'g': np.array([prop.g for prop in nonsat_props]),
                   'Z_liq': np.array([np.float64(prop.Liquid.Z) for prop in nonsat_props]),
                    'Z_vap': np.array([np.float64(prop.Vapor.Z) for prop in nonsat_props]),
                   'cp_liq': np.array([np.float64(prop.Liquid.cp) for prop in nonsat_props]),
                    'cp_vap': np.array([np.float64(prop.Vapor.cp) for prop in nonsat_props]),
                   'cv_liq': np.array([np.float64(prop.Liquid.cv) for prop in nonsat_props]),
                    'cv_vap': np.array([np.float64(prop.Vapor.cv) for prop in nonsat_props]),
                 }
    df_nonsat = pd.DataFrame(dict_nonsat)

    dict_Hcte = {'h': np.array([prop.h for prop in hcte_props]),
                 's': np.array([prop.s for prop in hcte_props]),
                 'x': np.array([prop.x for prop in hcte_props]),
                 'P': np.array([prop.P for prop in hcte_props]),
                  'T': np.array([prop.T for prop in hcte_props]),
                   'v': np.array([prop.v for prop in hcte_props]),
                   'u': np.array([prop.u for prop in hcte_props]),
                 'g': np.array([prop.g for prop in hcte_props]),
                 'Z_liq': np.array([np.float64(prop.Liquid.Z) for prop in hcte_props]),
                    'Z_vap': np.array([np.float64(prop.Vapor.Z) for prop in hcte_props]),
                 'cp_liq': np.array([np.float64(prop.Liquid.cp) for prop in hcte_props]),
                    'cp_vap': np.array([np.float64(prop.Vapor.cp) for prop in hcte_props]),
                 'cv_liq': np.array([np.float64(prop.Liquid.cv) for prop in hcte_props]),
                    'cv_vap': np.array([np.float64(prop.Vapor.cv) for prop in hcte_props]),
                 }
    df_hcte = pd.DataFrame(dict_Hcte)

    def region_teste(x):
        if x == 0:
            return 'Lsat'
        elif x == 1:
            return 'Vsat'
        else:
            return 'LV'
    df_sat['reg'] = df_sat['x'].apply(region_teste)  

    def region_teste2(x):
        if x == 0:
            return 'L'
        elif x == 1:
            return 'V'
        else:
            return 'LV'
    df_nonsat['reg'] = df_nonsat['x'].apply(region_teste2)  

    df_hcte['reg'] = df_hcte['x'].apply(lambda x: 'H cte')  

    df = pd.concat([df_sat, df_nonsat, df_hcte])

    df['h-u'] = df['h'] - df['u']
    df['T_grC'] = df['T'] - 273.15
    df['P_bar'] = df['P']*10
    df['Pv'] = df['P']*df['v']*1000

    #fig = px.line(df, x='s', y='h', color='reg')
    #fig.show()
    return df

def kit_termico_salvar(arq_kit = "C:\\Users\\Renato\\dev\\Dados\\kit Térmico\\KIT Térmico LIMPO.xls"):
    
    # usa as planilhas
    with pd.ExcelFile(arq_kit) as xls:
        list_df = [pd.read_excel(xls, i, usecols="A:H") for i in range(0,6)]
        print(len(list_df))
        df = pd.concat(list_df).reset_index()

    # usa as unidades
    df['flowrate'] = df['flowrate'].astype('pint[lb/h]')
    df['enthalpy'] = df['enthalpy'].astype('pint[BTU/lb]')
    df['pressure'] = df['pressure'].astype('pint[psi]')
    df['temp'] = df['temp'].astype('pint[degF]')
    df['MWT'] = df['MWT'].astype('pint[MW]')

    # convertendo
    df['flowrate'] = df['flowrate'].astype('pint[lb/h]')
    df['enthalpy'] = df['enthalpy'].astype('pint[BTU/lb]')
    df['pressure'] = df['pressure'].astype('pint[psi]')
    df['temp'] = df['temp'].astype('pint[degF]')
    df['MWT'] = df['MWT'].astype('pint[MW]')

    def get_props(l):
        P = l.pressure.to('MPa')
        P = P.magnitude
        #print(P)
        h = l.enthalpy.magnitude
        #print(h)
        a = None
        try:
            
            a = agua(P=P, h=h)
        except Exception as e:
            pass
        return a 
    df['iapws'] = df.apply(get_props, axis=1)
    def iapws_var(l, var):
        v = None
        if l is not None:
            try:
                v = getattr(l,var)
            except Exception as e:
                #str(l)
                #print(e, l, v)
                pass
            return v
        else: 
            return None
    df['s']=df.iapws.apply(iapws_var, args=('s',))
    df['MASSF'] = df.flowrate.pint.magnitude
    df['power'] = df.MWT.pint.magnitude
    df['P'] = df.pressure.pint.magnitude
    df['T'] = df.temp.pint.magnitude
    df['h'] = df.enthalpy.pint.magnitude
    df['x_97'] = df.iapws.apply(iapws_var, args=('x',))
    df.s.astype("pint[kJ/kg/K]")

    fff = df[df.no==1][['power', 'MASSF']].values
    df['MASSF_MAIN'] = None
    for i in fff:
        df['MASSF_MAIN'] = df.apply(lambda l: i[1] if l.power==i[0] else l['MASSF_MAIN'], axis=1)
        #print(.loc[df.power==i[0]] = i[1])
        #df[df.power==i[0]].loc['MASSF_MAIN'] = i[1]
    return df

#MONGO_DATABASE = 'Teste_1'

#ps = pysica.PySICA()