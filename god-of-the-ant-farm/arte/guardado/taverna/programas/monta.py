# junta o contrato: o cabeçalho e o §0 de sempre, os §1 a §13 novos, o §14 de sempre
import re,sys,os,subprocess
T='/tmp/claude-0/s/343347154028/scratchpad/pl/onda-t-fim/'; C=T+'god-of-the-ant-farm/planos/interiores-3-onda-t.md'
velho=subprocess.run(['git','-C',T,'show','6e23c523:god-of-the-ant-farm/planos/interiores-3-onda-t.md'],capture_output=True,text=True,check=True).stdout
a=velho.index('\n## 1. '); z=velho.index('\n## 14')
le=lambda n: open('txt/'+n+'.md').read().strip('\n')+'\n'
meio='\n'.join(le(n) for n in ('s1','s2a','s2b','s3','s4','s5','s7','s8','s10','s12'))+'\n'+le('s13')+'\n'+open('arq/plantas.md').read().strip('\n')+'\n\n---\n'
novo=velho[:a+1]+meio+velho[z:]
novo=re.sub(r'\n{3,}','\n\n',novo); novo=re.sub(r'(raio [0-9,]+); *\n',r'\1.\n',novo)
open(C,'w').write(novo)
D=os.path.dirname(C)+'/'
falta=sorted({l for l in re.findall(r'\]\(([^)#]+?)(?:#[^)]*)?\)',novo) if not l.startswith('http') and not os.path.exists(D+l)})
print(len(novo.split('\n')),'linhas,',len(novo)//1024,'KB; falta:',falta)
print([l for l in novo.split('\n') if l.startswith('## ')])
