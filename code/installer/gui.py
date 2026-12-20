"""Desktop installation window. No training, no terminal required."""
import os,queue,re,subprocess,sys,threading,tkinter as tk
from pathlib import Path
from tkinter import ttk,messagebox
ROOT=Path(__file__).resolve().parents[1]

class Installer:
    def __init__(self):
        self.window=tk.Tk();self.window.title('Instalar · Cartas locales')
        self.window.geometry('620x420');self.window.minsize(580,380)
        self.events=queue.Queue();self.running=False
        box=ttk.Frame(self.window,padding=28);box.pack(fill='both',expand=True)
        ttk.Label(box,text='Cartas locales',font=('',24,'bold')).pack(anchor='w')
        ttk.Label(box,text='Instalación',font=('',14)).pack(anchor='w',pady=(4,16))
        ttk.Label(box,text='Prepara el juego en esta carpeta y conserva tus partidas.\nIncluye la IA ya entrenada. No se ejecutará ningún entrenamiento.\nSi falta NumPy o Godot, los descargará durante la instalación.',wraplength=550).pack(anchor='w')
        ttk.Label(box,text='Carpeta: '+str(ROOT.parent),wraplength=550).pack(anchor='w',pady=(10,14))
        self.status=tk.StringVar(value='Pulsa Instalar para comenzar.')
        ttk.Label(box,textvariable=self.status,wraplength=550).pack(anchor='w')
        self.progress=ttk.Progressbar(box,mode='indeterminate');self.progress.pack(fill='x',pady=12)
        self.details=tk.Text(box,height=4,state='disabled',wrap='word');self.details.pack(fill='both',expand=True)
        buttons=ttk.Frame(box);buttons.pack(fill='x',pady=(14,0))
        self.install=ttk.Button(buttons,text='Instalar',command=self.start);self.install.pack(side='right')
        self.play=ttk.Button(buttons,text='Abrir juego',command=self.launch,state='disabled');self.play.pack(side='right',padx=8)
        self.window.protocol('WM_DELETE_WINDOW',self.close)
        self.window.after(150,self.poll)

    def start(self):
        if self.running:return
        self.running=True;self.install.configure(state='disabled');self.play.configure(state='disabled')
        self.status.set('Preparando dependencias y comprobando el juego…');self.progress.start(15)
        threading.Thread(target=self.worker,daemon=True).start()

    def worker(self):
        try:
            env=os.environ.copy();env['PYTHONUNBUFFERED']='1';env['OPENBLAS_NUM_THREADS']='1'
            p=subprocess.Popen([sys.executable,str(ROOT/'installer/install.py'),'--no-launch'],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
            for line in p.stdout:self.events.put(('line',re.sub(r'\x1b\[[0-9;]*m','',line).strip()))
            self.events.put(('done',p.wait()))
        except Exception as exc:self.events.put(('line',str(exc)));self.events.put(('done',1))

    def poll(self):
        while not self.events.empty():
            kind,value=self.events.get_nowait()
            if kind=='line':
                self.details.configure(state='normal');self.details.insert('end',value+'\n');self.details.see('end');self.details.configure(state='disabled')
            else:
                self.running=False;self.progress.stop();self.install.configure(state='normal',text='Volver a comprobar')
                self.status.set('Instalación terminada. Ya puedes abrir el juego.' if value==0 else 'No se completó la instalación. El detalle aparece arriba; tus partidas se conservan.')
                if value==0:self.play.configure(state='normal')
        self.window.after(150,self.poll)

    def launch(self):
        subprocess.Popen([sys.executable,str(ROOT/'installer/play.py')],cwd=ROOT)
        self.window.destroy()

    def close(self):
        if self.running:
            messagebox.showinfo('Instalación en curso','Espera a que termine antes de cerrar esta ventana.')
        else:self.window.destroy()

if __name__=='__main__':Installer().window.mainloop()
