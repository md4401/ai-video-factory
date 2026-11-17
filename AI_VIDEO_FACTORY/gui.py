"""Interface simples (tkinter): preencha os campos e clique em 'Iniciar producao'."""
import queue, sys, threading, tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, str(Path(__file__).parent))
from production.scripts.lib import config  # noqa: E402
import ai_video_factory as fab             # noqa: E402

cfg0 = config()
root = tk.Tk(); root.title("AI Video Factory"); root.geometry("560x470")
v = {k: tk.StringVar(value=str(x)) for k, x in (("tema", cfg0["tema"]), ("duracao", cfg0["duracao_segundos"]),
     ("estilo", cfg0["estilo_visual"]), ("idioma", cfg0["idioma"]), ("narracao", cfg0["narracao"]),
     ("formato", cfg0["formato"]), ("qualidade", cfg0["qualidade"]), ("destino", cfg0["pasta_destino"]))}
opts = {"idioma": list(cfg0["vozes"]), "narracao": ["masculina", "feminina", "nenhuma"],
        "formato": list(cfg0["formatos"]), "qualidade": list(cfg0["qualidades"])}
f = ttk.Frame(root, padding=14); f.pack(fill="both", expand=True); f.columnconfigure(1, weight=1)
for r, (k, rot) in enumerate((("tema", "Tema do video"), ("duracao", "Duracao (s)"), ("estilo", "Estilo visual"),
                              ("idioma", "Idioma"), ("narracao", "Narracao"), ("formato", "Formato"),
                              ("qualidade", "Qualidade"), ("destino", "Pasta de destino"))):
    ttk.Label(f, text=rot).grid(row=r, column=0, sticky="w", pady=4)
    w = ttk.Combobox(f, textvariable=v[k], values=opts[k], state="readonly") if k in opts else ttk.Entry(f, textvariable=v[k])
    w.grid(row=r, column=1, sticky="ew", pady=4)
ttk.Button(f, text="Escolher...", command=lambda: v["destino"].set(filedialog.askdirectory() or v["destino"].get())).grid(row=7, column=2, padx=4)
ttk.Label(f, text="(vazio = pasta output/ padrao)", foreground="gray").grid(row=8, column=1, sticky="w")
bar = ttk.Progressbar(f, maximum=100); bar.grid(row=10, column=0, columnspan=3, sticky="ew", pady=(18, 4))
msg = tk.StringVar(value="Pronto para iniciar"); ttk.Label(f, textvariable=msg, wraplength=500).grid(row=11, column=0, columnspan=3, sticky="w")
btn = ttk.Button(f, text="Iniciar producao"); btn.grid(row=9, column=0, columnspan=3, pady=10)
q = queue.Queue()


def trabalhar(cfg):
    try:
        q.put(("fim", str(fab.produzir(cfg, lambda p, m: q.put(("p", p, m))))))
    except Exception as e:
        q.put(("erro", str(e)))


def iniciar():
    try: dur = int(v["duracao"].get())
    except ValueError: return messagebox.showerror("Erro", "Duracao deve ser um numero")
    cfg = config()
    cfg.update(tema=v["tema"].get(), duracao_segundos=dur, estilo_visual=v["estilo"].get(), idioma=v["idioma"].get(),
               narracao=v["narracao"].get(), formato=v["formato"].get(), qualidade=v["qualidade"].get(), pasta_destino=v["destino"].get())
    btn.state(["disabled"]); bar["value"] = 0
    threading.Thread(target=trabalhar, args=(cfg,), daemon=True).start(); root.after(300, poll)


def poll():
    try:
        while True:
            m = q.get_nowait()
            if m[0] == "p": bar["value"] = m[1]; msg.set(m[2])
            elif m[0] == "fim": btn.state(["!disabled"]); bar["value"] = 100; msg.set("Concluido: " + m[1]); return
            else: btn.state(["!disabled"]); msg.set("Falhou: " + m[1]); return messagebox.showerror("Falhou", m[1] + "\nVeja logs/factory.log; reinicie para retomar.")
    except queue.Empty: pass
    root.after(300, poll)


btn.config(command=iniciar); root.mainloop()
