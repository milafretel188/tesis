#!/usr/local/bin/python
# latin-1
import os 
from datetime import datetime, timedelta,date
from time import sleep
#import sys
import json
from unidecode import unidecode
import pandas as pd
from tqdm import tqdm


import re



class ConcatDF():
    def __init__(self,path_hist,path_today,name_csv):
        self.unicod={
                '\u00e1':'a',  # á
                '\u00e9':'e',  #= é
                '\u00ed':'i',  #= í
                '\u00f3':'o',  #= ó
                '\u00fa':'u',  #= ú
                '\u00f1':'n'   #= 'ñ'
                   }
        self.path_hist=path_hist
        self.path_today=path_today
        self.name_csv=name_csv
        
    def NormString(self,nombre):
        if str(nombre)!= 'nan':
            nombre = nombre.lower()
        else:
            nombre = 'ERROR'
        nombre  = re.sub("[.,;]+", "", nombre)
        nombre  = re.sub(r"([0-9]+(\.[0-9]+)?)",r" \1 ", nombre).strip()
        ejemplo = re.sub('(?<=[([]) +| +(?=[)\]])'," ", nombre)
        aux     = [unidecode(palabra) if 'ñ' not in palabra else palabra for palabra in ejemplo.split()]
        aux     = ' '.join(aux)
        aux     = re.sub(r'(?:(?<=\/) | (?=\/))',"", aux)   # juntar slash con sus palabras colindantes
        if '/' in aux:
            aux = aux.replace('/', ' o ')
        if '(' and ')' in aux:
            aux = aux.replace('(','')
            aux = aux.replace(')','')

        aux     = aux.split()
        aux     = ['litros' if x=='lt' or x=='l' else x for x in aux]
        aux     = ['gramos' if x=='gr' or x=='g' else x for x in aux]
        aux     = ['unidad' if x=='unid' else x for x in aux]
        aux     = ['mililitros' if x=='ml' else x for x in aux]
        aux     = ['santa' if x=='sta' else x for x in aux]
        aux     = [x for x in aux if x !='fresco']

        aux     = ' '.join(aux) 

        return aux
    
    def cleanString(self,nombre):
        if str(nombre)!= 'nan':
            nombre = nombre.lower()
        else:
            nombre = 'ERROR'
        cadena  = nombre
        ejemplo = re.sub('(?<=[([]) +| +(?=[)\]])'," ", cadena)
        aux     = [unidecode(palabra) if 'ñ' not in palabra else palabra for palabra in ejemplo.split()]
        aux     = ' '.join(aux)
        aux     = re.sub('(?<=[([]) +| +(?=[)\]])',"", aux) # eliminar espacios en blancos entre el parentesis y la palabra
        aux     = re.sub(r'(?:(?<=\/) | (?=\/))',"", aux)   # juntar slash con sus palabras colindantes

        if 'var.' in aux:
            aux = aux.replace('var.', 'variedad')
        if 'holantau' in aux or 'holantao' in aux and 'organica' in aux:
            aux = aux.replace('holantau', 'holantao')
            aux = aux.replace('/', ' ')
        if '/' in aux:
            aux = aux.replace('/', ' o ')
        if '(' and ')' in aux:
            aux = aux.replace('(','')
            aux = aux.replace(')','')

        return aux
    
    def build_txtfile(self,info):
        name_txt="info_productos/info_prod_{}.txt".format(date.today().strftime("%Y%m%d"))
        name_p,uni_p,ciu=info
        if not os.path.isdir("./info_productos"):
            os.mkdir('./info_productos')
        
        if os.path.isfile(name_txt):
            file1 = open(name_txt, "a")
            s="{} Producto: {}, unidadMedidad: {}, Equivalencia: {},  Ciudad: {}\n".format(datetime.now().strftime('%H:%M:%S'),name_p,uni_p[0],uni_p[1],ciu)
            file1.write(s)
            file1.close()

        else:
            
            file1 = open(name_txt, "w")
            
            s="{} Productos Nuevos\nproducto: {}, unidadMedidad: {}, Equivalencia: {}, ciudad: {}\n".format(date.today().strftime('%Y-%m-%d'),name_p,uni_p[0],uni_p[1],ciu)
            file1.write(s)
            file1.close()
        
    
    def CheckColumns(self,dh,dt):
        colum_not=[]
        colum_in=[]
        count=0
        for c in dt.columns.tolist():
            if c not in dh.columns.tolist():
                colum_not.append(c)
            elif c in dh.columns.tolist():
                colum_in.append(c)
                count+=1
        if len(colum_in)>0:
            for e in colum_in:
                dh[e]=dt[e]

        if count==dt.columns.shape[0]:
            #print('')
            return (dh,pd.DataFrame())
        
        return (dh,dt[colum_not]) if len(colum_not)>0 else (dh,dt)
    
    def body(self):
        df_today=pd.read_csv(self.path_today, sep=';', encoding='utf-8-sig') if type(self.path_today)==str else self.path_today ##
        df_historico= pd.read_csv(self.path_hist, sep=';', encoding='utf-8-sig') if type(self.path_hist)==str else self.path_hist
        df_historico=df_historico.drop('Ubigeo',axis=1) if 'Ubigeo' in df_historico.columns.tolist() else df_historico #se elimina la columna Ubigeo
        
        c_r_t=df_today['Ciudad'].unique().tolist()
        for i in range(len(c_r_t)):
            c_r_t[i]=self.cleanString(c_r_t[i])


        ciu_hist=df_historico['Ciudad'].unique().tolist()
        for p in range(len(ciu_hist)):
            ciu_hist[p]=self.cleanString(ciu_hist[p])
        
        f=open('../sisap/ciudades.json')
        ubigeo_list = json.load(f)
        ubigeo_list = dict((self.cleanString(v),k) for k,v in ubigeo_list.items())
        
        df_hist_copy=df_historico
        df_hist_copy['Ciudad']=df_hist_copy['Ciudad'].replace(df_hist_copy['Ciudad'].unique().tolist(),ciu_hist)

        df_t_copy=df_today
        df_t_copy['Ciudad']=df_t_copy['Ciudad'].replace(df_t_copy['Ciudad'].unique().tolist(),c_r_t)
        
        for ciudad in ciu_hist:
            if ciudad not in c_r_t:
                print('no hay data de la ciudad {} en el reporte diario'.format(ciudad))
                prod_temp=df_hist_copy[df_hist_copy['Ciudad']==ciudad]
                dates=df_t_copy.columns[5:].tolist()
                #size_p=prod_temp.shape[0]
                data={'Producto':prod_temp['Producto'].tolist(),'Unidad medida':prod_temp['Unidad medida'].tolist(),'Equivalencia':prod_temp['Equivalencia'].tolist(),'Ciudad':prod_temp['Ciudad'].tolist(),'Ubigeo':[ubigeo_list[city] for city in prod_temp['Ciudad'].tolist()]}
                for idx in range(df_t_copy.columns[5:].shape[0]):
                    data[dates[idx]]=['n.d.' for _ in range(prod_temp.shape[0])]

                df_t_copy=pd.concat([df_t_copy,pd.DataFrame(data)])
                
        for cc in c_r_t:
            if cc not in ciu_hist:
                
                prod_temp=df_t_copy[df_t_copy['Ciudad']==cc]
                dates=df_hist_copy.columns[4:].tolist()
                data_={'Producto':prod_temp['Producto'].tolist(),'Unidad medida':prod_temp['Unidad medida'].tolist(),'Equivalencia':prod_temp['Equivalencia'].tolist(),'Ciudad':prod_temp['Ciudad'].tolist()}#'Ubigeo':[ubigeo_list[city] for city in prod_temp['Ciudad'].tolist()]
                for idx in range(df_hist_copy.columns[4:].shape[0]):
                    data_[dates[idx]]=['n.d.' for _ in range(prod_temp.shape[0])]
                    
                df_hist_copy=pd.concat([df_hist_copy,pd.DataFrame(data_)])
        
        ciu_hist=df_hist_copy['Ciudad'].unique().tolist()
        final_dfs=[]
        
        for i in range(len(ciu_hist)):
            df_ciu_t=df_t_copy[df_t_copy['Ciudad']==ciu_hist[i]].copy()
            df_ciu_h=df_hist_copy[df_hist_copy['Ciudad']==ciu_hist[i]].copy()
            
            ###eliminando tildes y ñ de los nombres de cada producto para esta region del reporte historico
            prod_unid_h=[{self.NormString(self.cleanString(i)):j} for i,j in zip(df_ciu_h['Producto'].tolist(),zip(df_ciu_h['Unidad medida'].tolist(),df_ciu_h['Equivalencia'].tolist()))] 
            
            
            prod_ciud_hist=[list(q.keys())[0] for q in prod_unid_h]

            prod_unid_t=[{self.NormString(self.cleanString(i)):j} for i,j in zip(df_ciu_t['Producto'].tolist(),zip(df_ciu_t['Unidad medida'].tolist(),df_ciu_t['Equivalencia'].tolist()))]
            prod_ciud_today=[list(q.keys())[0] for q in prod_unid_t]


            df_ciu_t['Producto']=df_ciu_t['Producto'].replace(df_ciu_t['Producto'].tolist(),prod_ciud_today)
            df_ciu_h['Producto']=df_ciu_h['Producto'].replace(df_ciu_h['Producto'].tolist(),prod_ciud_hist)

            prod_u_in_h_not_t=[] ##producto y unidad 
            for p in prod_unid_h:
                if p not in prod_unid_t:
                    prod_u_in_h_not_t.append(p)
                 ####se obtienen los productos que estan en el reporte historico y que no estan en el reporte diario

            prod_u_in_t_not_h=[]
            
            for p in prod_unid_t:
                if p not in prod_unid_h:
                    prod_u_in_t_not_h.append(p)
                    
                    ###########-->>build Log
                    self.build_txtfile((list(p.keys())[0],list(p.values())[0],ciu_hist[i]))
                    ##########
            #print('Se han encontrado {} nuevos productos para {}, revisar /info_productos/'.format(len(prod_u_in_t_not_h),ciu_hist[i])
            try:
                idx=df_ciu_t.columns.tolist().index('Ubigeo')
                df_ciu_t=df_ciu_t.drop(df_ciu_t.columns.tolist()[idx],axis=1)
            except ValueError:
                print("Error: la columna Ubigeo no existe en el data frame")

                ##########

            new_df_t=pd.DataFrame()
            new_df_h=pd.DataFrame()
            df_ciu_t=df_ciu_t.sort_values(by=['Producto','Unidad medida','Equivalencia'])
            #col=['Producto']+df_ciu_t.columns[2:].tolist() #['Producto','Ciudad']
            #print(col)
            df_ciu_t1=df_ciu_t #df_ciu_t[col]

            m=df_ciu_t.columns[4:].tolist() #[date1,date2,date3,...]


            if len(prod_u_in_h_not_t)>0:
                unidM = [list(q.values())[0][0] for q in prod_u_in_h_not_t]
                equiv_ = [list(q.values())[0][1] for q in prod_u_in_h_not_t]
                
                temp={'Producto':[list(q.keys())[0] for q in prod_u_in_h_not_t],'Unidad medida':unidM,'Equivalencia':equiv_,'Ciudad':[ciu_hist[i] for _ in range(len(prod_u_in_h_not_t))]}
                for p in range(df_ciu_t.columns[4:].shape[0]):
                    temp[m[p]]=['n.d.' for _ in range(len(prod_u_in_h_not_t))]

                new_df_t=pd.concat([df_ciu_t1,pd.DataFrame(temp)])
                new_df_t=new_df_t.sort_values(by=['Producto','Unidad medida','Equivalencia'])
                new_df_t=new_df_t.reset_index(drop=True)
                new_df_t=new_df_t.iloc[:,4:]

            m1=df_ciu_h.columns[4:].tolist()


            if len(prod_u_in_t_not_h)>0:     ###llenar los productos que estan en el reporte diario, mas no en el historico, estos productos se añaden en el historico

                unidM=[list(j.values())[0][0] for j in prod_u_in_t_not_h]
                equiv_=[list(j.values())[0][1] for j in prod_u_in_t_not_h]
                
                temp1={'Producto':[list(q.keys())[0] for q in prod_u_in_t_not_h],'Unidad medida':unidM,'Equivalencia':equiv_,'Ciudad':[ciu_hist[i] for _ in range(len(prod_u_in_t_not_h))]}
                for j in range(df_ciu_h.columns[4:].shape[0]):
                    temp1[m1[j]]=['n.d.' for _ in range(len(prod_u_in_t_not_h))]

                new_df_h=pd.concat([df_ciu_h,pd.DataFrame(temp1)])
                new_df_h=new_df_h.sort_values(by=['Producto','Unidad medida','Equivalencia'])
                new_df_h=new_df_h.reset_index(drop=True)

            ####>>>>>>>>>>>>>>>
            df_t=df_ciu_t1.reset_index(drop=True).iloc[:,4:] if new_df_t.empty else new_df_t
            df_h=df_ciu_h.sort_values(by=['Producto','Unidad medida','Equivalencia']).reset_index(drop=True) if new_df_h.empty else new_df_h


            assert df_t.shape[0]==df_h.shape[0], "la cantidad de registros no coinciden para {}, ya que {}!={}".format(ciu_hist[i],df_t.shape[0],df_h.shape[0])

            df_h,df_t = self.CheckColumns(df_h,df_t)

            df_final=pd.concat([df_h,df_t],axis=1)
            final_dfs.append(df_final)
            
        merge=pd.DataFrame()
        print('Actualizando data de mercados mayoristas')
        for p in tqdm(final_dfs):
            merge=pd.concat([merge,p])


        idx=merge.columns.tolist().index('Ciudad')
        if 'Ubigeo' not in merge.columns.tolist():
            merge.insert(idx+1,'Ubigeo',[ubigeo_list[i] for i in merge['Ciudad'].tolist()])
        merge.to_csv(self.name_csv,index=False, sep=";", encoding='utf-8-sig')
        
    
    def run(self):
        self.body()
        print("complete concat....")