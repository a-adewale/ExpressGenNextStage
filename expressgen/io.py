from pathlib import Path
def atomic_write(path,text):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True); tmp=p.with_suffix(p.suffix+".tmp"); tmp.write_text(text); tmp.replace(p)
