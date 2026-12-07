# Warp ayarlarından iTerm2 Dynamic Profile üretir (Dracula varsayılan + ~/.warp/themes).
import json, os, re, uuid
def rgb(h):
    h = h.lstrip('#'); r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    return {"Red Component": r, "Green Component": g, "Blue Component": b, "Alpha Component": 1, "Color Space": "sRGB"}
def theme(name, bg, fg, accent, normal, bright, sel=None):
    order = ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]
    p = {"Name": name, "Guid": str(uuid.uuid5(uuid.NAMESPACE_DNS, "huseyin-iterm-" + name)),
         "Normal Font": "JetBrainsMonoNF-Regular 13", "Non Ascii Font": "JetBrainsMonoNF-Regular 13",
         "Use Non-ASCII Font": False, "Horizontal Spacing": 1, "Vertical Spacing": 1,
         "Cursor Type": 1, "Blinking Cursor": True, "Use Bold Font": True, "Unlimited Scrollback": True,
         "Option Key Sends": 2, "Right Option Key Sends": 0, "Silence Bell": True,
         "Custom Directory": "Recycle", "Columns": 120, "Rows": 34,
         "Background Color": rgb(bg), "Foreground Color": rgb(fg), "Bold Color": rgb(fg),
         "Cursor Color": rgb(accent), "Cursor Text Color": rgb(bg), "Link Color": rgb(accent),
         "Selection Color": rgb(sel or "#44475a"), "Selected Text Color": rgb(fg),
         "Tags": ["warp'tan aktarıldı"]}
    for i, c in enumerate(order):
        p[f"Ansi {i} Color"] = rgb(normal[c]); p[f"Ansi {i+8} Color"] = rgb(bright[c])
    return p
profiles = [theme("Hüseyin (Dracula)", "#282a36", "#f8f8f2", "#bd93f9",
    dict(black="#21222c", red="#ff5555", green="#50fa7b", yellow="#f1fa8c", blue="#bd93f9", magenta="#ff79c6", cyan="#8be9fd", white="#f8f8f2"),
    dict(black="#6272a4", red="#ff6e6e", green="#69ff94", yellow="#ffffa5", blue="#d6acff", magenta="#ff92df", cyan="#a4ffff", white="#ffffff"))]
tdir = os.path.expanduser("~/.warp/themes")
for f in sorted(os.listdir(tdir)):
    if not f.endswith(".yaml"): continue
    txt = open(os.path.join(tdir, f)).read()
    get = lambda k, s=txt: re.search(rf'^\s*{k}:\s*"?(#[0-9a-fA-F]{{6}})', s, re.M).group(1)
    sec = lambda n: {c: re.search(rf'{c}:\s*"?(#[0-9a-fA-F]{{6}})', txt.split(n + ':')[1]).group(1)
                     for c in ["black", "red", "green", "yellow", "blue", "magenta", "cyan", "white"]}
    # bright/normal blokları ayrı ayrı okunur
    br = txt.split("bright:")[1].split("normal:")[0]; nr = txt.split("normal:")[1]
    pick = lambda s: {c: re.search(rf'{c}:\s*"?(#[0-9a-fA-F]{{6}})', s).group(1) for c in ["black","red","green","yellow","blue","magenta","cyan","white"]}
    profiles.append(theme(f[:-5].replace("_", " ").title(), get("background"), get("foreground"), get("accent"), pick(nr), pick(br)))
out = os.path.expanduser("~/Library/Application Support/iTerm2/DynamicProfiles/huseyin-warp.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
json.dump({"Profiles": profiles}, open(out, "w"), indent=1, ensure_ascii=False)
print(out, [p["Name"] for p in profiles]); print("DRACULA_GUID", profiles[0]["Guid"])
