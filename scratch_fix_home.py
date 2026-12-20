import pathlib
import sys

p = pathlib.Path(r"c:\Users\Priyanshu\OneDrive\Desktop\DELVE\app\templates\main\home.html")
t = p.read_text(encoding="utf-8")

old = """                    <p class="dlv-text-muted small mb-0">See your score immediately, read clear explanations and keep track of past attempts.</p>
                </div>
            </div>
        </div>
            </div>
        </div>
    </div>
</section>
"""
new = """                    <p class="dlv-text-muted small mb-0">See your score immediately, read clear explanations and keep track of past attempts.</p>
                </div>
            </div>
        </div>
    </div>
</section>
"""
if old not in t:
    print("MISSING TAIL")
    sys.exit(1)
t = t.replace(old, new, 1)
p.write_text(t, encoding="utf-8")
print("home.html fixed OK")
