import pathlib

p = pathlib.Path(r"c:\Users\Priyanshu\OneDrive\Desktop\DELVE\app\templates\main\home.html")
t = p.read_text(encoding="utf-8")

old = """            <div class="row g-4" data-dlv-reveal>
            <div class="col-md-4">
                <div class="dlv-step-card text-center">"""
new = """        <div class="row g-4" data-dlv-reveal>
            <div class="col-md-4">
                <div class="dlv-step-card text-center">"""
if old not in t:
    print("MISSING")
else:
    t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")
    print("indent fixed OK")
