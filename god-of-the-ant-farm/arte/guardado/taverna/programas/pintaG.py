import sys,time; from casasG import *
hs=lambda h:6+(h/24-.02)/.71*13
DU=((.013,.023,.070),(.135,.075,.055)); DIA=((.13,.24,.50),(.52,.50,.46))
ESC=1.62   # a chave da exposicao, a mesma para as seis
PORTA=dict(romano=(romano,(4.86,-.78,1.66),(4.70,3.2,1.24)),grego=(grego,(1.14,.10,1.65),(1.78,8,1.62)),egipcio=(egipcio,(2.35,-.35,1.62),(3.1,8,1.75)),asteca=(asteca,(4.75,-.45,1.65),(4.75,8,1.55)),nordico=(nordico,(4.3,-.42,1.60),(4.3,8,1.50)),classico=(classico,(4.0,.08,1.60),(4.0,8,-1.0)))
RUA=dict(romano=(romano,(2.9,-5.6,1.75),(4.4,3,1.65)),grego=(grego,(1.62,-6.3,1.70),(4.0,3,1.90)),egipcio=(egipcio,(2.6,-6.6,1.7),(3.9,3,2.15)),asteca=(asteca,(3.2,-5.6,1.75),(4.1,3,1.55)),nordico=(nordico,(3.0,-5.4,1.75),(4.0,3,1.85)),classico=(classico,(2.6,-7.0,1.75),(3.9,3,2.1)))
def faz(povo,vista='porta',W=192,H=108,spp=16,nome=None,ce=CEU_DUSK,arg={},hora=12,sol=(0,0,0),claro=1.0,me=.075,comp=.93,chave=.135):
    f,cam,alvo=(PORTA if vista=='porta' else RUA)[povo] if isinstance(vista,str) and vista in('porta','rua') else vista
    c=f(**arg); return acende(c,cam,alvo,V74,hora=hora,W=W,HH=H,spp=spp,nev=0,exp=ESC,saltos=4,interior=0,ceu=ce,sol=sol,nome=nome or f'{povo}-{vista}',sem=3,sat=.92,comp=comp,chave=chave,me=me,crepus=1)
if __name__=='__main__':
    for a in sys.argv[1:]: p,v=a.split(':'); faz(p,v)

def dia(povo,vista='porta',h=15.0,W=256,H=144,spp=14,nome=None,me=.42,sol=(9.5,7.6,5.2),ce=DIA,comp=.90):
    f={'romano':d_romano,'grego':d_grego,'egipcio':d_egipcio,'asteca':d_asteca,'nordico':d_nordico,'classico':d_classico}[povo]; _,cam,alvo=(PORTA if vista=='porta' else RUA)[povo] if isinstance(vista,str) else (0,*vista)
    return acende(f(),cam,alvo,V74,hora=hs(h),W=W,HH=H,spp=spp,nev=0,exp=ESC,saltos=4,interior=0,ceu=ce,sol=sol,nome=nome or f'{povo}-{vista}-dia',sem=3,sat=.94,comp=comp,chave=.135,me=me,crepus=1)
