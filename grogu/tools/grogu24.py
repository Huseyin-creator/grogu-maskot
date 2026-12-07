# 24x24 elle çizilmiş Grogu (3D modelin önden görüntüsü referans alındı).
# Sol yarı çiziliyor, sağ yarı aynalanıyor.
PAL = {'.':None,'o':'#34432D','g':'#93B07F','s':'#6F8C60','h':'#B4CB9E','p':'#D39A8E',
       'k':'#120E0B','w':'#F5F2E8','n':'#56704B','c':'#B7AC94','C':'#8E846F',
       'r':'#9A8E7B','R':'#726858','t':'#5A4636'}
L = [
"............","............","............",
".........ooo",
".......oohhh",
"......ohhggg",
"......oggggg",
"oo....oggggg",
"ohgoooggwkkg",
".ogpppggkkkg",
"..oggpggkkkg",
"...oooggskkn",
"......osggsn",
".....ccccccc",
"...ccccccccc",
"..cccCcccccC",
"..rrCCccccCt",
".rrrrrrrrrrt",
"rrrrRrrrrrrt",
"RrrrRrrrrrrt",
"gg.Rrrrrrrrt",
"gn.Rrrrrrrrt",
"...RRrrrrrrt",
"...RRRRRRRRR",
]
assert all(len(r)==12 for r in L) and len(L)==24
G = [list(r + r[::-1]) for r in L]
G[8][13], G[8][15] = 'w', 'k'          # iki gözde de parıltı sol üstte
for y in range(16, 23): G[y][12] = 'r'  # dikiş tek çizgi
GRID = [''.join(r) for r in G]
if __name__ == '__main__':
    print('\n'.join(GRID))
