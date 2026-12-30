from provaN import vis
FN=(.003,.075,1.45,3.1,.3,.3,7.6,7.7,.62,.66,.78,2.6); FP_=(.005,.07,.8,2.6,.6,1.1,7.4,7.7,.62,.62,.68,.5); FA=(.002,.012,1.8,3.2,.3,.3,7.6,7.7,.62,.60,.62,.3); FE=(.003,.02,1.6,2.4,.6,.6,7.3,7.3,.6,.62,.66,.6)
LUA=(.034,.045,.074); KG=dict(sol=LUA,hora=15.5,fumo=None,ce=((.007,.012,.036),(.030,.036,.062))); KP=dict(KG,hora=16.5,sol=(.026,.036,.062)); CE_E=((.030,.050,.130),(.10,.085,.095))
VI={   # vista: (camera, alvo, abertura, tom)
 'nordico-porta':((4.86,.56,1.60),(3.37,4.0,1.26),88,dict(fumo=FN,me=.15,comp=1.0)),'nordico-rua':((8.6,-6.0,1.75),(3.7,2.0,1.85),58,dict(me=.040,fumo=None)),'nordico-dois':((4.45,3.66,1.22),(1.58,2.72,1.06),50,dict(fumo=FN,me=.17,comp=1.0)),'nordico-dentro':((4.1,1.05,1.60),(6.55,4.2,1.80),84,dict(fumo=FN,me=.15,comp=1.0)),
 'classico-porta':((4.0,.95,1.30),(4.0,8,1.0),84,dict(fumo=FP_,me=.20,comp=1.0)),'classico-rua':((.6,-6.2,1.75),(4.1,2.5,1.35),58,dict(me=.045,fumo=None)),'classico-dois':((3.7,3.0,.20),(1.60,3.05,.0),54,dict(fumo=FP_,me=.18,comp=1.0)),
 'asteca-porta':((4.75,-.16,1.65),(4.75,8,1.40),84,dict(fumo=FA,me=.15,comp=1.0)),'asteca-rua':((.9,-5.6,1.75),(4.7,3,1.45),60,dict(me=.045,fumo=None)),'asteca-tambor':((5.62,7.10,1.85),(4.45,4.9,.45),76,dict(me=.16,comp=1.0,fumo=None)),
 'egipcio-porta':((2.30,.70,1.62),(3.95,8,1.56),86,dict(fumo=FE,me=.10,comp=.95,ce=CE_E)),'egipcio-rua':((6.9,-6.4,1.7),(3.5,3,2.05),60,dict(me=.045,fumo=None)),'egipcio-dois':((2.15,6.82,2.05),(6.92,4.72,.98),40,dict(fumo=FE,me=.10,comp=.95,ce=CE_E)),
 'grego-porta':((1.30,.66,1.62),(1.86,8,1.72),58,dict(me=.13,comp=1.0,**KP)),'grego-rua':((1.55,-6.3,1.70),(4.0,3,1.95),62,dict(me=.030,**KG)),'grego-dois':((1.92,5.45,1.56),(3.28,3.40,1.40),58,dict(me=.13,comp=1.0,**KP))}
def fin(c,nome,W=816,H=459,spp=5,pre='L-'):
    cam,alvo,f,k=VI[nome]; vis(c,cam,alvo,f,W,H,spp,nome=pre+nome,**k)
VI.update({'romano-porta':((4.95,-.50,1.66),(4.35,3.2,1.28),82,dict(me=.17,comp=1.0,fumo=(.55,.0,0,1.6,6.45,2.75,7.55,3.85,.80,.80,.80,1.0))),'romano-rua':((2.3,-5.7,1.75),(4.5,3,1.70),62,dict(me=.05,fumo=None)),'romano-dois':((1.60,.16,1.52),(1.245,2.14,1.37),42,dict(me=.13,comp=1.0,fumo=None))})

VI.update({'egipcio-terraco':((5.45,6.98,4.22),(6.45,2.4,3.66),90,dict(fumo=None,me=.075,comp=.95,ce=((.012,.020,.058),(.050,.066,.115)),sol=(.10,.135,.21),hora=15.6))})
