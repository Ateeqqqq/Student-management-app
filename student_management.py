"""Student Management System - desktop edition.
Inspired by the public Student-Management-System repository by TechyAnkit7.
This is an independently rewritten, expanded implementation.
"""
import csv
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from datetime import datetime

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "students.db"

class StudentDB:
    def __init__(self):
        with self.connect() as con:
            con.execute('''CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY, name TEXT NOT NULL, age INTEGER NOT NULL,
                course TEXT NOT NULL, level TEXT NOT NULL, extra TEXT NOT NULL,
                phone TEXT DEFAULT '', email TEXT DEFAULT '', created_at TEXT NOT NULL)''')
    def connect(self):
        con = sqlite3.connect(DB_PATH)
        con.row_factory = sqlite3.Row
        return con
    def all(self, search=''):
        with self.connect() as con:
            q = f"%{search.strip()}%"
            return con.execute('''SELECT * FROM students WHERE student_id LIKE ? OR name LIKE ? OR course LIKE ? ORDER BY name COLLATE NOCASE''',(q,q,q)).fetchall()
    def save(self, values, editing=False):
        with self.connect() as con:
            if editing:
                con.execute('''UPDATE students SET name=?,age=?,course=?,level=?,extra=?,phone=?,email=? WHERE student_id=?''',
                    (values['name'],values['age'],values['course'],values['level'],values['extra'],values['phone'],values['email'],values['student_id']))
            else:
                con.execute('''INSERT INTO students VALUES (?,?,?,?,?,?,?,?,?)''',
                    (values['student_id'],values['name'],values['age'],values['course'],values['level'],values['extra'],values['phone'],values['email'],datetime.now().isoformat(timespec='seconds')))
    def delete(self, sid):
        with self.connect() as con: con.execute('DELETE FROM students WHERE student_id=?',(sid,))
    def count(self):
        with self.connect() as con:
            total=con.execute('SELECT COUNT(*) FROM students').fetchone()[0]
            ug=con.execute("SELECT COUNT(*) FROM students WHERE level='UG'").fetchone()[0]
            return total,ug,total-ug

class App(tk.Tk):
    BG='#f3f6fb'; NAVY='#172b4d'; BLUE='#2457c5'; TEXT='#263449'
    def __init__(self):
        super().__init__(); self.db=StudentDB(); self.selected_id=None
        self.title('CampusDesk | Student Management'); self.geometry('1120x720'); self.minsize(940,620); self.configure(bg=self.BG)
        self.style=ttk.Style(self); self.style.theme_use('clam')
        self.style.configure('Treeview',rowheight=31,font=('Segoe UI',10),background='white',fieldbackground='white',foreground=self.TEXT)
        self.style.configure('Treeview.Heading',font=('Segoe UI',9,'bold'),background='#e8eef8',foreground=self.NAVY,relief='flat')
        self.style.map('Treeview',background=[('selected','#dce7ff')],foreground=[('selected',self.NAVY)])
        self.build(); self.refresh()
    def build(self):
        header=tk.Frame(self,bg=self.NAVY,height=82); header.pack(fill='x'); header.pack_propagate(False)
        tk.Label(header,text='CAMPUSDESK',font=('Segoe UI',19,'bold'),fg='white',bg=self.NAVY).pack(anchor='w',padx=28,pady=(13,0))
        tk.Label(header,text='STUDENT MANAGEMENT SYSTEM  •  DESKTOP EDITION',font=('Segoe UI',8,'bold'),fg='#b9c9e8',bg=self.NAVY).pack(anchor='w',padx=30)
        stats=tk.Frame(self,bg=self.BG); stats.pack(fill='x',padx=24,pady=17)
        self.stat_labels=[]
        for title in ('TOTAL STUDENTS','UNDERGRADUATE','POSTGRADUATE'):
            card=tk.Frame(stats,bg='white',highlightbackground='#e0e7f1',highlightthickness=1); card.pack(side='left',fill='x',expand=True,padx=(0,12))
            tk.Label(card,text=title,font=('Segoe UI',8,'bold'),fg='#718096',bg='white').pack(anchor='w',padx=16,pady=(12,0))
            v=tk.Label(card,text='0',font=('Segoe UI',22,'bold'),fg=self.NAVY,bg='white'); v.pack(anchor='w',padx=16,pady=(0,10)); self.stat_labels.append(v)
        body=tk.Frame(self,bg=self.BG); body.pack(fill='both',expand=True,padx=24,pady=(0,18))
        left=tk.Frame(body,bg='white',highlightbackground='#e0e7f1',highlightthickness=1,width=340); left.pack(side='left',fill='y'); left.pack_propagate(False)
        tk.Label(left,text='Student details',font=('Segoe UI',14,'bold'),fg=self.NAVY,bg='white').pack(anchor='w',padx=18,pady=(17,2))
        tk.Label(left,text='Add a new record or select a row to edit.',font=('Segoe UI',8),fg='#718096',bg='white').pack(anchor='w',padx=18,pady=(0,12))
        form=tk.Frame(left,bg='white'); form.pack(fill='x',padx=18)
        self.vars={k:tk.StringVar() for k in ('student_id','name','age','course','level','extra','phone','email')}
        self.field(form,'Student ID *','student_id'); self.field(form,'Full name *','name'); self.field(form,'Age *','age')
        self.field(form,'Course *','course')
        tk.Label(form,text='Student category',bg='white',fg=self.TEXT,font=('Segoe UI',9,'bold')).pack(anchor='w',pady=(7,3))
        combo=ttk.Combobox(form,textvariable=self.vars['level'],values=['UG','PG'],state='readonly'); combo.pack(fill='x',ipady=4); combo.current(0); combo.bind('<<ComboboxSelected>>',self.level_changed)
        self.extra_label=tk.Label(form,text='Year / semester *',bg='white',fg=self.TEXT,font=('Segoe UI',9,'bold')); self.extra_label.pack(anchor='w',pady=(7,3))
        self.entry(form,'extra')
        self.field(form,'Phone','phone'); self.field(form,'Email','email')
        actions=tk.Frame(left,bg='white'); actions.pack(fill='x',padx=18,pady=15)
        self.action(actions,'Save student',self.save,self.BLUE).pack(fill='x',pady=3)
        row=tk.Frame(actions,bg='white'); row.pack(fill='x')
        self.action(row,'Clear',self.clear,'#e9eef7',fg=self.NAVY).pack(side='left',fill='x',expand=True,padx=(0,4))
        self.action(row,'Delete',self.remove,'#fff0f0',fg='#b42318').pack(side='left',fill='x',expand=True,padx=(4,0))
        right=tk.Frame(body,bg='white',highlightbackground='#e0e7f1',highlightthickness=1); right.pack(side='left',fill='both',expand=True,padx=(15,0))
        top=tk.Frame(right,bg='white'); top.pack(fill='x',padx=18,pady=16)
        tk.Label(top,text='Student directory',font=('Segoe UI',14,'bold'),fg=self.NAVY,bg='white').pack(side='left')
        self.search=tk.StringVar(); se=ttk.Entry(top,textvariable=self.search,width=25); se.pack(side='right',ipady=5); se.bind('<KeyRelease>',lambda e:self.refresh())
        tk.Label(top,text='SEARCH  ',font=('Segoe UI',8,'bold'),fg='#718096',bg='white').pack(side='right')
        cols=('student_id','name','age','course','level','extra')
        self.tree=ttk.Treeview(right,columns=cols,show='headings',selectmode='browse')
        headings={'student_id':'STUDENT ID','name':'NAME','age':'AGE','course':'COURSE','level':'TYPE','extra':'YEAR / TOPIC'}
        widths={'student_id':105,'name':155,'age':55,'course':115,'level':65,'extra':115}
        for c in cols: self.tree.heading(c,text=headings[c]); self.tree.column(c,width=widths[c],anchor='w')
        self.tree.pack(fill='both',expand=True,padx=18); self.tree.bind('<<TreeviewSelect>>',self.select)
        foot=tk.Frame(right,bg='white'); foot.pack(fill='x',padx=18,pady=12)
        tk.Label(foot,text='Select a student to load their details into the form.',bg='white',fg='#718096',font=('Segoe UI',8)).pack(side='left')
        self.action(foot,'Export CSV',self.export,'#e9eef7',fg=self.NAVY).pack(side='right')
        tk.Label(self,text='Data is stored locally in students.db  •  Keep a backup of this file.',bg=self.BG,fg='#718096',font=('Segoe UI',8)).pack(anchor='w',padx=26,pady=(0,8))
    def field(self,parent,label,key):
        tk.Label(parent,text=label,bg='white',fg=self.TEXT,font=('Segoe UI',9,'bold')).pack(anchor='w',pady=(6,3)); self.entry(parent,key)
    def entry(self,parent,key):
        e=ttk.Entry(parent,textvariable=self.vars[key]); e.pack(fill='x',ipady=4); return e
    def action(self,parent,text,cmd,bg,fg='white'):
        return tk.Button(parent,text=text,command=cmd,bg=bg,fg=fg,activebackground=bg,activeforeground=fg,relief='flat',bd=0,cursor='hand2',font=('Segoe UI',9,'bold'),padx=12,pady=8)
    def level_changed(self,event=None): self.extra_label.config(text='Year / semester *' if self.vars['level'].get()=='UG' else 'Research topic *')
    def values(self):
        d={k:v.get().strip() for k,v in self.vars.items()}
        if not all(d[k] for k in ('student_id','name','age','course','level','extra')): raise ValueError('Please complete all fields marked with *.')
        try: age=int(d['age'])
        except: raise ValueError('Age must be a whole number.')
        if not 1<=age<=120: raise ValueError('Age must be between 1 and 120.')
        d['age']=age
        if d['email'] and ('@' not in d['email'] or '.' not in d['email'].split('@')[-1]): raise ValueError('Enter a valid email address.')
        return d
    def save(self):
        try:
            d=self.values(); editing=self.selected_id is not None
            if editing and d['student_id']!=self.selected_id: raise ValueError('Student ID cannot be changed while editing.')
            self.db.save(d,editing); self.refresh(); self.clear(); messagebox.showinfo('Saved','Student record saved successfully.')
        except sqlite3.IntegrityError: messagebox.showerror('Duplicate ID','That student ID already exists.')
        except ValueError as e: messagebox.showerror('Check details',str(e))
    def refresh(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for s in self.db.all(self.search.get()): self.tree.insert('','end',values=(s['student_id'],s['name'],s['age'],s['course'],s['level'],s['extra']))
        total,ug,pg=self.db.count()
        for label,value in zip(self.stat_labels,(total,ug,pg)): label.config(text=str(value))
    def select(self,event=None):
        sel=self.tree.selection()
        if not sel:return
        sid=self.tree.item(sel[0],'values')[0]
        s=next((x for x in self.db.all() if x['student_id']==sid),None)
        if not s:return
        self.selected_id=sid
        for k in self.vars: self.vars[k].set(str(s[k] if s[k] is not None else ''))
        self.level_changed()
    def clear(self):
        self.selected_id=None
        for v in self.vars.values():v.set('')
        self.vars['level'].set('UG'); self.level_changed()
        for x in self.tree.selection():self.tree.selection_remove(x)
    def remove(self):
        sid=self.vars['student_id'].get().strip()
        if not sid: messagebox.showwarning('Select student','Select a student or enter a student ID first.'); return
        if not any(s['student_id']==sid for s in self.db.all()): messagebox.showerror('Not found','No student found with that ID.'); return
        if messagebox.askyesno('Confirm deletion',f'Delete student {sid}? This cannot be undone.'):
            self.db.delete(sid); self.refresh(); self.clear()
    def export(self):
        rows=self.db.all()
        if not rows: messagebox.showinfo('No data','There are no student records to export.'); return
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV file','*.csv')],initialfile='student_records.csv')
        if not path:return
        with open(path,'w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f); w.writerow(rows[0].keys()); w.writerows([tuple(r) for r in rows])
        messagebox.showinfo('Export complete',f'Exported {len(rows)} records.')

if __name__=='__main__':
    App().mainloop()
