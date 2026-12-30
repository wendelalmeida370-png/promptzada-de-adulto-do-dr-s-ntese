import sys
from norteG import *
from pintaG import DU,DIA,ESC as EX,hs
FU=(.010,.075,1.5,3.3,.3,.3,7.6,7.7,.60,.62,.70,.0)
def vis(c,cam,alvo,fovh,W=320,H=180,spp=8,nome='t',ce=DU,me=.07,comp=.95,sol=(0,0,0),hora=12,fumo=FU,**k):
    fv=2*math.degrees(math.atan(math.tan(math.radians(fovh/2))*H/W)); return acende(c,cam,alvo,fv,hora=hora,W=W,HH=H,spp=spp,nev=0,exp=EX,saltos=4,interior=0,ceu=ce,sol=sol,nome=nome,sem=3,sat=.94,comp=comp,chave=.135,me=me,crepus=1,fumo=fumo,**k)
if __name__=='__main__':
    c=nortec()
    vis(c,(4.65,-.35,1.62),(4.55,8,1.42),84,nome='tN-porta')
    vis(c,(8.4,-6.2,1.75),(3.9,2.0,1.75),62,nome='tN-rua',me=.05,fumo=None)
    vis(c,(4.60,3.95,1.24),(1.35,2.55,1.22),66,nome='tN-dois')
    vis(c,(4.2,1.0,1.60),(6.6,4.2,1.75),84,nome='tN-dentro')
