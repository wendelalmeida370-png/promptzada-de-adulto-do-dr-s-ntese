# o pintor da fila: fica de pe, e recebe os trabalhos (um por vez) como linhas de python em fila/*.py
import os,sys,time,traceback,importlib,resource
os.chdir('/tmp/claude-0/s/343347154028/scratchpad/onda-t/fim'); sys.path.insert(0,'.')
while not os.path.exists('fila/FIM'):
    L=sorted(f for f in os.listdir('fila') if f.endswith('.py'))
    if not L: time.sleep(.4); continue
    f='fila/'+L[0]; s=open(f).read(); os.rename(f,'feito/'+L[0]); t=time.time(); u=resource.getrusage(resource.RUSAGE_SELF).ru_utime; open('fila.log','a').write(time.strftime('%T')+' comeca '+L[0]+'\n')
    pid=os.fork()
    if pid==0:
        try: exec(compile(s,L[0],'exec'),{'__name__':'__main__'})
        except BaseException: open('fila.log','a').write(traceback.format_exc()[-900:])
        open('fila.log','a').write('%s acaba %s %.0f s, cpu %.1f\n'%(time.strftime('%T'),L[0],time.time()-t,resource.getrusage(resource.RUSAGE_SELF).ru_utime)); os._exit(0)
    os.waitpid(pid,0)
