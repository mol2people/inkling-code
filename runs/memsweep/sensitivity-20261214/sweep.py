"""Bounded paired RAM sweep. Run with the named inkling interpreter."""
import csv, datetime, hashlib, json, signal, subprocess, sys, time, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[2]))
import inkling, membench

cfg = inkling.Config(port=8092)
end = min(time.time()+525, float(sys.argv[1])) if len(sys.argv)>1 else time.time()+525
code = """Implement a robust Python module using only NumPy for maximum likelihood estimation of an irregularly observed stationary AR(1) process with unknown mean and variance. Include the exact profile negative log likelihood, stable computations near phi=1, input validation, estimation by bounded scalar optimization, and unit tests against a dense Gaussian likelihood. Provide complete runnable code and explain the mathematical derivation."""
pairs = [('ud-pi','14G'),('ud-pi','14.5G'),('apex-pi','13.25G'),('apex-pi','14G'),
         ('ud-pi','13.25G'),('ud-pi','15G'),('apex-pi','14.5G'),('apex-pi','15G')]
plan = pairs + pairs[::-1] + [('ud-pi','14.25G'),('apex-pi','13.75G')]
def interrupt(*args):
    raise KeyboardInterrupt
signal.signal(signal.SIGTERM,interrupt)
signal.signal(signal.SIGALRM,interrupt)
signal.alarm(max(1,int(end-time.time())))
def measure(i,model,cap):
    if inkling.port_open(cfg) or inkling.port_open(inkling.Config()) or inkling.job_bootstrapped(inkling.Config()):
        raise RuntimeError('busy port or managed job')
    if subprocess.run(['/usr/bin/pgrep','-f',r'[s]plash serve|[r]unboth\.py|[r]unqwen\.py'],stdout=subprocess.DEVNULL).returncode!=1:
        raise RuntimeError('another server or benchmark')
    cmd=inkling.splash_command(model,cap)
    cmd[cmd.index('--port')+1]=str(cfg.port)
    start=time.monotonic()
    print(i,model,cap,datetime.datetime.now(),flush=True)
    with (OUT/f'{i:02}-{model}-{cap}.log').open('x') as log:
        proc=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        try:
            while True:
                if proc.poll() is not None or time.monotonic()-start>42:
                    raise RuntimeError('startup failed')
                status=inkling.probe_status(cfg)
                if status and status.get('ready'):
                    assert status['instance']['pid']==proc.pid and status['instance']['model']==inkling.MODELS[model]['id']
                    break
                time.sleep(.25)
            load=round(time.monotonic()-start,2)
            for label,prompt,n in [('warm',membench.PROMPT,64),('math',membench.PROMPT,384),('code1',code,320),('code2',code,320)]:
                body=dict(model=inkling.ALIAS,messages=[dict(role='user',content=prompt)],max_tokens=n,temperature=0.)
                req=urllib.request.Request(cfg.base_url+'/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
                t=time.monotonic()
                with urllib.request.urlopen(req,timeout=40) as response:
                    result=json.load(response)
                wall=time.monotonic()-t
                tok=result['usage']['completion_tokens']
                st=inkling.probe_status(cfg)
                assert st['instance']['pid']==proc.pid
                mem=st['memory_actual']
                ex=st.get('streamed_experts') or {}
                msg=result['choices'][0]['message']
                row=dict(launch=i,model=model,cap=cap,trial=label,ts=datetime.datetime.now().isoformat(timespec='seconds'),
                         tokens=tok,wall_s=round(wall,4),tok_s=round(tok/wall,3),load_s=load,
                         allocated_gib=round(mem['current_bytes']/2**30,3),peak_gib=round(mem['peak_bytes']/2**30,3),
                         resident=ex.get('resident'),experts=ex.get('experts'),pressure=st.get('memory_pressure'),
                         text_hash=hashlib.sha256(str((msg.get('reasoning_content'),msg.get('content'))).encode()).hexdigest()[:12])
                if not out.tell(): csv.DictWriter(out,row.keys()).writeheader()
                csv.DictWriter(out,row.keys(),lineterminator='\n').writerow(row)
                out.flush()
                print(label,tok,row['tok_s'],flush=True)
        finally:
            if proc.poll() is None:
                proc.terminate()
                try: proc.wait(timeout=6)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()

with (OUT/'raw.csv').open('x',newline='') as out:
    for i,(model,cap) in enumerate(plan,1):
        if end-time.time()<32: break
        measure(i,model,cap)
