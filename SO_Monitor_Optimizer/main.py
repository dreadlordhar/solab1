import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv, time, os
from collections import deque
import psutil
from algorithms import schedule, allocate, pages

BG='#101827'; PANEL='#1e293b'; FG='#e2e8f0'; BLUE='#60a5fa'; GREEN='#34d399'
CPU_ALGS=['FCFS','SJF','SRTF','Round Robin','Priority']; MEM_ALGS=['First Fit','Next Fit','Best Fit','Worst Fit']; PAGE_ALGS=['FIFO','LRU','NRU','Second Chance']

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('SO Monitor & Optimizer'); self.geometry('1150x740'); self.minsize(850,600); self.configure(bg=BG)
        style=ttk.Style(self); style.theme_use('clam'); style.configure('.',background=PANEL,foreground=FG,fieldbackground=PANEL,font=('Segoe UI',10)); style.configure('Treeview',background=PANEL,fieldbackground=PANEL,foreground=FG,rowheight=25); style.configure('Treeview.Heading',background='#334155',foreground=FG); style.map('Treeview',background=[('selected','#31598a')]); style.configure('TNotebook',background=BG); style.configure('TNotebook.Tab',padding=(13,10)); style.map('TNotebook.Tab',background=[('selected','#31598a')]); style.configure('TButton',padding=7)
        tk.Label(self,text='SO Monitor & Optimizer',font=('Segoe UI',23,'bold'),bg=BG,fg=BLUE).pack(anchor='w',padx=20,pady=12)
        self.tabs=ttk.Notebook(self); self.tabs.pack(fill='both',expand=True,padx=15,pady=(0,15)); self.frames={}; self.results={}; self.history=deque(maxlen=60); self.samples=deque(maxlen=3600); self.process_cache={}
        for name in ['Dashboard','Processes','CPU Scheduler','Memory Allocation','Page Replacement','Reports']:
            f=ttk.Frame(self.tabs,padding=12); self.tabs.add(f,text=name); self.frames[name]=f
        self.dashboard(); self.processes(); self.cpu(); self.memory(); self.page(); self.reports(); psutil.cpu_percent(); self.after(1000,self.refresh)
    def table(self,parent,columns,height=10):
        frame=ttk.Frame(parent); frame.pack(fill='both',expand=True,pady=6); tree=ttk.Treeview(frame,columns=columns,show='headings',height=height); scroll=ttk.Scrollbar(frame,orient='vertical',command=tree.yview); tree.configure(yscrollcommand=scroll.set); scroll.pack(side='right',fill='y'); tree.pack(side='left',fill='both',expand=True)
        for c in columns: tree.heading(c,text=c); tree.column(c,width=90,anchor='center')
        return tree
    def fill(self,tree,rows):
        tree.delete(*tree.get_children());
        for r in rows: tree.insert('', 'end',values=r)
    def entry(self,parent,label,default):
        ttk.Label(parent,text=label).pack(anchor='w',pady=(7,2)); v=tk.StringVar(value=default); ttk.Entry(parent,textvariable=v).pack(fill='x'); return v
    def choice(self,parent,values):
        v=tk.StringVar(value=values[0]); ttk.Combobox(parent,textvariable=v,values=values,state='readonly').pack(anchor='w',pady=6); return v
    def guarded(self,fn):
        try: fn()
        except (ValueError,IndexError) as e: messagebox.showerror('Date invalide',str(e))
    def dashboard(self):
        f=self.frames['Dashboard']; self.metrics=tk.StringVar(); ttk.Label(f,textvariable=self.metrics,font=('Segoe UI',19,'bold')).pack(anchor='w',pady=12); self.alert=tk.StringVar(); ttk.Label(f,textvariable=self.alert).pack(anchor='w'); self.graph=tk.Canvas(f,bg=BG,height=320,highlightthickness=0); self.graph.pack(fill='both',expand=True,pady=12); ttk.Label(f,text='CPU (albastru) / RAM (verde) • ultimele 60 de masuratori').pack(anchor='w'); ttk.Button(f,text='Export monitorizare CSV',command=lambda:self.export(['Timp','CPU %','RAM %','Disk %'],list(self.samples))).pack(anchor='w',pady=8)
    def refresh(self):
        cpu=psutil.cpu_percent(); ram=psutil.virtual_memory(); disk=psutil.disk_usage(os.path.abspath(os.sep)); self.history.append((cpu,ram.percent)); self.samples.append((time.strftime('%Y-%m-%d %H:%M:%S'),cpu,ram.percent,disk.percent)); self.metrics.set(f'CPU {cpu:.1f}%     RAM {ram.percent:.1f}%     DISK {disk.percent:.1f}%'); self.alert.set('Atentie: consum CPU sau RAM peste 80%' if max(cpu,ram.percent)>80 else 'Resurse in limitele pragului configurat (80%).'); c=self.graph; c.delete('all'); w=max(c.winfo_width(),100); h=max(c.winfo_height(),100)
        for y in range(0,101,25):
            yy=10+(100-y)*(h-30)/100; c.create_line(40,yy,w-10,yy,fill='#334155'); c.create_text(20,yy,text=str(y),fill=FG)
        for idx,col in enumerate([BLUE,GREEN]):
            pts=[coord for i,p in enumerate(self.history) for coord in (40+i*(w-50)/59,10+(100-p[idx])*(h-30)/100)]
            if len(pts)>2:c.create_line(*pts,fill=col,width=2)
        if self.tabs.index('current')==1:self.update_processes()
        self.after(1000,self.refresh)
    def processes(self):
        f=self.frames['Processes']; ttk.Label(f,text='Procese reale Windows / sistem gazda. CPU per proces poate depasi 100% pe mai multe nuclee.').pack(anchor='w'); self.proc_table=self.table(f,['PID','Proces','CPU %','RAM RSS MB'],18); ttk.Button(f,text='Actualizeaza',command=self.update_processes).pack(anchor='w')
    def update_processes(self):
        rows=[]; new={}
        for p in psutil.process_iter(['pid','name','memory_info','create_time']):
            try:
                key=(p.pid,p.info['create_time']); obj=self.process_cache.get(key,p); new[key]=obj; cpu=obj.cpu_percent(None); mem=p.info['memory_info']; rows.append((p.pid,p.info['name'],round(cpu,1),round(mem.rss/1048576,1) if mem else 0))
            except (psutil.Error, OSError):continue
        self.process_cache=new; self.fill(self.proc_table,sorted(rows,key=lambda r:r[2],reverse=True))
    def cpu(self):
        f=self.frames['CPU Scheduler']; ttk.Label(f,text='Format: nume,sosire,durata,prioritate; prioritate numerica mai mica = mai mare.').pack(anchor='w'); self.cpu_input=self.entry(f,'Procese (separate prin ; )','P1,0,8,2; P2,1,4,1; P3,2,2,3; P4,3,5,2'); self.quantum=self.entry(f,'Cuantum Round Robin','2'); self.cpu_alg=self.choice(f,CPU_ALGS); ttk.Button(f,text='Simuleaza si compara',command=lambda:self.guarded(self.run_cpu)).pack(anchor='w'); self.gantt=tk.Canvas(f,bg=BG,height=80,highlightthickness=0); self.gantt.pack(fill='x',pady=5); self.cpu_table=self.table(f,['Proces','Sosire','Durata','Prioritate','Final','Rotatie','Asteptare','Raspuns'],4); self.cpu_summary=tk.StringVar(); ttk.Label(f,textvariable=self.cpu_summary,wraplength=950).pack(anchor='w')
    def run_cpu(self):
        pp=[]
        for item in self.cpu_input.get().split(';'):
            n,a,b,p=item.strip().split(','); pp.append((n.strip(),int(a),int(b),int(p)))
        q=int(self.quantum.get()); selected=self.cpu_alg.get(); comparison=[]
        for alg in CPU_ALGS:
            timeline,rows=schedule(pp,alg,q); comparison.append((alg,*[round(sum(r[i] for r in rows)/len(rows),3) for i in (6,5,7)]))
            if alg==selected:self.fill(self.cpu_table,rows); self.draw_gantt(timeline)
        self.results['CPU']=(['Algoritm','Asteptare medie','Rotatie medie','Raspuns mediu'],comparison); self.cpu_summary.set(' | '.join(f'{a}: asteptare {b}' for a,b,_,_ in comparison)); self.update_reports()
    def draw_gantt(self,timeline):
        c=self.gantt; c.delete('all'); w=max(c.winfo_width(),500)-30; end=timeline[-1][2]; colors=['#2563eb','#059669','#7c3aed','#b45309','#be185d']; names=list(dict.fromkeys(n for n,_,_ in timeline))
        for n,a,b in timeline:
            x=15+a*w/end; xx=15+b*w/end; c.create_rectangle(x,12,xx,49,fill=colors[names.index(n)%len(colors)],outline=BG); c.create_text((x+xx)/2,30,text=n,fill='white'); c.create_text(x,63,text=str(a),fill=FG)
        c.create_text(15+w,63,text=str(end),fill=FG)
    def memory(self):
        f=self.frames['Memory Allocation']; self.holes=self.entry(f,'Blocuri libere (KB)','32,40,65,26,6,18,20,32'); self.requests=self.entry(f,'Cereri procese (KB)','15,30,5,10,20'); self.mem_alg=self.choice(f,MEM_ALGS); ttk.Button(f,text='Simuleaza si compara',command=lambda:self.guarded(self.run_mem)).pack(anchor='w'); self.mem_table=self.table(f,['Proces','Cerere KB','Bloc','Spatiu liber dupa alocare'],8); self.mem_table.column('Spatiu liber dupa alocare',width=400); self.mem_summary=tk.StringVar(); ttk.Label(f,textvariable=self.mem_summary,wraplength=950).pack(anchor='w')
    def run_mem(self):
        holes=[int(x) for x in self.holes.get().split(',')]; req=[int(x) for x in self.requests.get().split(',')]; comp=[]
        for alg in MEM_ALGS:
            rows,left=allocate(holes,req,alg); count=sum(r[2] is not None for r in rows); comp.append((alg,count,sum(left),max(left),round(1-max(left)/sum(left),3) if sum(left) else 0))
            if alg==self.mem_alg.get():self.fill(self.mem_table,[(f'P{k}',s,i if i else 'Refuzat',', '.join(map(str,l))) for k,s,i,l in rows])
        self.results['Memory']=(['Algoritm','Alocate','Liber KB','Cel mai mare bloc KB','Fragmentare externa'],comp); self.mem_summary.set(' | '.join(f'{a}: {b}/{len(req)} alocate, max {d} KB' for a,b,c,d,e in comp)); self.update_reports()
    def page(self):
        f=self.frames['Page Replacement']; self.refs=self.entry(f,'Referinte (W pentru scriere, de ex. 2W)','7,0,1,2W,0,3,0,4W,2,3,0,3,2'); self.capacity=self.entry(f,'Numar cadre RAM','3'); self.reset=self.entry(f,'NRU: reset bit R la fiecare N referinte','4'); self.page_alg=self.choice(f,PAGE_ALGS); ttk.Button(f,text='Simuleaza si compara',command=lambda:self.guarded(self.run_pages)).pack(anchor='w'); self.page_table=self.table(f,['Pagina','Operatie','Rezultat','Victima','Cadre RAM'],8); self.page_summary=tk.StringVar(); ttk.Label(f,textvariable=self.page_summary,wraplength=950).pack(anchor='w')
    def run_pages(self):
        refs=[]
        for s in self.refs.get().upper().split(','):
            s=s.strip(); w=s.endswith('W'); p=int(s[:-1] if w else s); 
            if p<0:raise ValueError('Pagina trebuie sa fie pozitiva sau zero.')
            refs.append((p,w))
        cap=int(self.capacity.get()); reset=int(self.reset.get()); comp=[]
        for alg in PAGE_ALGS:
            rows,faults,writes=pages(refs,cap,alg,reset); comp.append((alg,faults,len(refs)-faults,round(faults/len(refs)*100,2),writes))
            if alg==self.page_alg.get():self.fill(self.page_table,[(p,w,r,'-' if v is None else v,', '.join(map(str,l))) for p,w,r,v,l in rows])
        self.results['Pages']=(['Algoritm','Page faults','Hits','Fault %','Scrieri la evacuare'],comp); self.page_summary.set(' | '.join(f'{a}: {b} faults' for a,b,_,_,_ in comp)); self.update_reports()
    def reports(self):
        f=self.frames['Reports']; ttk.Label(f,text='Rezultatele ultimei simulari din fiecare modul.').pack(anchor='w'); self.report_text=tk.Text(f,bg=BG,fg=FG,font=('Consolas',11),wrap='word'); self.report_text.pack(fill='both',expand=True,pady=8); self.report_text.configure(state='disabled'); bar=ttk.Frame(f); bar.pack(fill='x');
        for key in ['CPU','Memory','Pages']:ttk.Button(bar,text='Export '+key,command=lambda k=key:self.export(*self.results[k]) if k in self.results else messagebox.showinfo('Raport','Ruleaza mai intai simularea.')).pack(side='left',padx=4)
    def update_reports(self):
        self.report_text.configure(state='normal'); self.report_text.delete('1.0','end')
        for key,(header,rows) in self.results.items():
            self.report_text.insert('end',key+'\n'+' | '.join(header)+'\n');
            for row in rows:self.report_text.insert('end',' | '.join(map(str,row))+'\n')
            self.report_text.insert('end','\n')
        self.report_text.configure(state='disabled')
    def export(self,header,rows):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')]);
        if path:
            try:
                with open(path,'w',newline='',encoding='utf-8-sig') as f: writer=csv.writer(f,delimiter=';'); writer.writerow(header); writer.writerows(rows)
                messagebox.showinfo('Export','Fisier salvat.')
            except OSError as e:messagebox.showerror('Export',str(e))

if __name__=='__main__':App().mainloop()
